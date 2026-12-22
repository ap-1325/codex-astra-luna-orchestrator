#!/usr/bin/env python3
"""Jednorazowy test dwóch zadań GPT-6 Luna w Codex Cloud. Python 3.9+.

Bez parametrów sprawdza klienta. Nie mierzy CPU ani pamięci klienta.
Parametr --run wysyła dwa krótkie zadania.
Wymaga Codex CLI od wersji 0.175.0 z opcją „exec --cloud” i logowania przez ChatGPT.
Opis nowej komendy https://github.com/openai/codex/releases/tag/rust-v0.175.0
Zadania mogą zużyć limit planu lub kredyty zgodnie z ustawieniami konta.
Nie używa OpenAI API jako alternatywy, nie modyfikuje repozytorium i nie ponawia zleceń.
"""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile

MODEL = "gpt-6-luna"
CHECK_SECS = 20
TIMEOUT = 240


def diagnosis(raw):
    for text, description in [
        ("model is not supported", "wybrany model nie jest obsługiwany przez tę sesję"),
        ("missing ChatGPT account ID", "brak identyfikatora konta ChatGPT w poświadczeniu CLI"),
        ("cloud requires a selected account", "brak wybranego konta ChatGPT"),
        ("sign in with chatgpt", "wymagane logowanie przez ChatGPT"),
        ("credential expired", "logowanie wygasło"),
        ("401 unauthorized", "odmowa uwierzytelnienia (401)"),
        ("403 forbidden", "odmowa dostępu (403)"),
        ("not supported by the cloud", "brak obsługi Cloud dla tej sesji"),
        ("cloud cannot enforce", "niezgodne wymagania środowiska lub organizacji"),
        ("rate limit", "osiągnięty limit użycia"),
        ("upgrade required", "wymagana aktualizacja"),
        ("connection failed", "nieudane połączenie"),
        ("unexpected argument", "wersja CLI nie obsługuje podanej opcji"),
    ]:
        if text.lower() in raw.lower():
            return description
    return "brak potwierdzenia zakończenia, sprawdź stan w Codex Cloud"


def prompt(label, nonce):
    return f"""Jednorazowy test pracy równoległej {label}. Uruchom w terminalu tylko to
jedno polecenie i odeślij dokładnie jedną linię wyniku. Nie zmieniaj plików,
nie otwieraj projektu, nie używaj sieci ani subagentów. Nie podawaj surowego
identyfikatora systemu. Gdy terminal jest niedostępny, odpowiedz BRAK.
python3 - <<'END'
import hashlib, pathlib, time
start = time.time_ns() // 1000000
boot = pathlib.Path("/proc/sys/kernel/random/boot_id").read_bytes().strip()
tag = hashlib.sha256(b"{nonce}" + boot).hexdigest()[:20]
time.sleep({CHECK_SECS})
print("PROBE-{nonce[:8]}-{label}", start, time.time_ns() // 1000000, tag)
END
"""


def parse_result(raw, label, nonce, returncode):
    result = dict(thread=None, done=False, verified=False, window=None, error="")
    match = re.compile(r"PROBE-" + nonce[:8] + "-" + label +
                       r"\s+(\d{13})\s+(\d{13})\s+([0-9a-f]{20})\b")
    collected = {"terminal": set(), "answer": set()}
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        name = event.get("type")
        if name == "thread.started":
            thread = event.get("thread_id")
            if isinstance(thread, str) and re.fullmatch(r"[a-zA-Z0-9_-]{4,128}", thread):
                result["thread"] = thread
        elif name == "turn.completed":
            result["done"] = True
        elif name == "item.completed":
            item = event.get("item") or {}
            if not isinstance(item, dict):
                continue
            if item.get("type") == "command_execution" and item.get("exit_code") == 0:
                source, data = "terminal", item.get("aggregated_output") or ""
            elif item.get("type") == "agent_message":
                source, data = "answer", item.get("text") or ""
            else:
                continue
            if not isinstance(data, str):
                continue
            for begin, end, tag in match.findall(data):
                if CHECK_SECS * 1000 - 200 <= int(end) - int(begin) <= TIMEOUT * 1000:
                    collected[source].add((int(begin), int(end), tag))
    if returncode or not result["done"] or not result["thread"]:
        result["done"] = False
        result["error"] = diagnosis(raw)
        return result
    readings = collected["terminal"] or collected["answer"]
    if len(readings) != 1:
        result["error"] = "zadanie zakończone, brak jednoznacznego pomiaru"
    else:
        result["window"] = next(iter(readings))
        result["verified"] = bool(collected["terminal"])
    return result


def launch(binary, label, nonce, directory):
    # Treść polecenia jest przekazywana na stdin. Brak automatycznej powtórki.
    try:
        p = subprocess.run(
            [binary, "exec", "--cloud", "--model", MODEL, "--json", "--skip-git-repo-check", "-"],
            input=prompt(label, nonce), cwd=directory, text=True, encoding="utf-8",
            errors="replace", timeout=TIMEOUT, capture_output=True,
        )
        return parse_result(p.stdout + "\n" + p.stderr, label, nonce, p.returncode)
    except subprocess.TimeoutExpired as ex:
        data = ex.stdout or b""
        if isinstance(data, bytes):
            data = data.decode("utf-8", "replace")
        result = parse_result(data, label, nonce, 1)
        result["error"] = "limit czasu klienta, sprawdź w Cloud, czy zadanie nadal działa"
        return result
    except OSError as ex:
        return {"error": "nie można uruchomić CLI (" + type(ex).__name__ + ")"}


def summary(results):
    for label, r in zip("AB", results):
        ident = "wątek utworzony" if r.get("thread") else "brak potwierdzenia utworzenia wątku"
        state = r.get("error") or ("wynik z terminala" if r.get("verified") else "wynik z odpowiedzi modelu")
        print(f"{label} • {ident} • {state}")
    a, b = results
    if not all(x.get("thread") and x.get("done") for x in results):
        print("Brak potwierdzenia wykonania dwóch zadań. Nie ponawiaj bez sprawdzenia historii.")
        return 2
    if a["thread"] == b["thread"]:
        print("Oba wyniki pochodzą z jednego wątku.")
        return 2
    print("Zakończyły się dwa oddzielne wątki Codex Cloud.")
    if not all(x.get("window") for x in results):
        print("Nie ustalono, czy działały na różnych maszynach równocześnie.")
        return 3
    x, y = a["window"], b["window"]
    overlap = max(0, min(x[1], y[1]) - max(x[0], y[0])) / 1000
    print("Odciski rozruchu systemu są " + ("różne." if x[2] != y[2] else "identyczne."))
    print(f"Wspólny czas wykonywania poleceń wynosi {overlap:.3f} s przy zgodnych zegarach.")
    if not a["verified"] or not b["verified"]:
        print("CLI nie udostępnił dwóch wyników terminala. Pomiar oparty na odpowiedzi modelu jest orientacyjny.")
        return 3
    if overlap < 1 or x[2] == y[2]:
        print("Brak wystarczających dowodów na równoległą pracę odrębnych środowisk.")
        return 3
    print("Zarejestrowano nakładające się pomiary z terminali i różne odciski rozruchu.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", action="store_true", help="wyślij dokładnie dwie próby Cloud w ramach konta ChatGPT")
    parser.add_argument("--codex", default="codex", help="ścieżka do programu Codex CLI")
    args = parser.parse_args()
    binary = shutil.which(args.codex)
    if not binary:
        print("Nie znaleziono Codex CLI. Podaj --codex ze ścieżką do klienta.")
        return 1
    binary = os.path.abspath(binary)
    with tempfile.TemporaryDirectory(prefix="codex-cloud-check-") as directory:
        def check(*argv):
            r = subprocess.run([binary, *argv], cwd=directory, capture_output=True, timeout=20,
                               encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
            return r.stdout + "\n" + r.stderr if not r.returncode else ""
        try:
            version = re.search(r"codex-cli [\w.-]+", check("--version"))
            print(version.group() if version else "Codex CLI")
            help_text = check("exec", "--help")
            if not re.search(r"(?m)^\s*--cloud(?:\s|$)", help_text) or "--model" not in help_text:
                print("Do testu potrzebujesz klienta z opcją codex exec --cloud (od wersji 0.175.0).")
                return 1
            if not re.search(r"(?mi)^\s*logged in (?:using|with) ChatGPT\b", check("login", "status")):
                print("Nie potwierdzono logowania przez ChatGPT. Nie uruchomiono testu.")
                return 1
        except (OSError, subprocess.TimeoutExpired) as e:
            print("Sprawdzenie klienta nie powiodło się.", type(e).__name__)
            return 1
        print("CLI obsługuje --cloud i zgłasza logowanie przez ChatGPT. Dostęp do usługi wymaga osobnego testu.")
        if not args.run:
            print("Sprawdzenie lokalne zakończone. Opcja --run wyśle dwa zadania i może zużyć limit planu lub kredyty.")
            return 0
        nonce = secrets.token_hex(16)
        print(f"Rozpoczynam dwie próby Cloud na {MODEL}. Bez automatycznych ponowień ani zmiany modelu.", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            jobs = []
            for label in "AB":
                work = Path(directory) / label
                work.mkdir()
                jobs.append(pool.submit(launch, binary, label, nonce, work))
            return summary([job.result() for job in jobs])


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    sys.exit(main())
