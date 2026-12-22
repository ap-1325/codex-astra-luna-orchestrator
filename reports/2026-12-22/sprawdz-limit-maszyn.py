#!/usr/bin/env python3
"""Odtwarza pomiar z załącznika. Nie uruchamia zadań Cloud ani połączeń z siecią."""

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def check(ok, where):
    if not ok:
        raise ValueError(f"Niezgodność danych w {where}")


def peak(windows):
    """Przedziały [początek, koniec). Remisy rozstrzyga czas, a potem kolejność."""
    events = defaultdict(lambda: [set(), set()])
    for name, (start, end) in windows.items():
        check(start < end, name)
        events[start][1].add(name)
        events[end][0].add(name)
    best = (0, 0)
    names = []
    left = right = None
    active = set()
    for instant, (ended, begun) in sorted(events.items()):
        active.difference_update(ended)
        active.update(begun)
        if not active:
            continue
        until = min(windows[label][1] for label in active)
        candidate = (len(active), until - instant)
        if candidate > best:
            best, names, left, right = candidate, sorted(active), instant, until
    return dict(peak=best[0], start_us=left, end_us=right,
                overlap_us=best[1], members=names)


def verify(batch, known, guard):
    s, rows, identity = batch["summary"], batch["rows"], batch["identity"]
    code = s["batch"]
    labels = {row["label"] for row in rows}
    check(len(labels) == len(rows) == s["sent"] <= s["expected"], code)
    check(labels.isdisjoint(known), code)
    sources = [r["from"] for r in rows if r["from"]]
    check(len(set(sources)) == len(sources) == s["requested_resume"], code)
    check(all(parent in known for parent in sources), code)
    check(sum(r["model_verified"] for r in rows) == s["models"], code)
    check(sum(r["history_verified"] for r in rows) == s["history"], code)
    check(sum(r["thread_unique"] for r in rows) == s["distinct_threads"], code)
    check(identity["sender_tag_matches"] == 0, code)
    check(identity["unchanged"] + identity["changed"] == identity["compared_resumed"], code)
    check(sum("recheck" in r for r in rows) == s.get("rechecks", 0), code)
    turns, probes = {}, {}
    for row in rows:
        name, e = row["label"], row["events_us"]
        check(0 <= e["start"] <= e["end"] <= s["wall_us"], name)
        if row["exit_code"] == 0 and row["thread_unique"] and "turn.completed" in e:
            a, b = e["turn.started"], e["turn.completed"]
            check(e["start"] <= e["thread.started"] <= a < b <= e["end"], name)
            turns[name] = (a, b)
        if "recheck" in row:
            extra = row["recheck"]
            prev = extra["first_attempt"]
            check(extra["same_thread"] and prev["label"] == name, name)
            check(not prev["valid"] and prev["model_verified"], name)
            check(prev["events_us"]["turn.completed"] < extra["offset_us"] <= e["start"], name)
        if not row["valid"]:
            check("start_us" not in row and "end_us" not in row, name)
            continue
        check(name in turns and row["model_verified"] and row["history_verified"], name)
        check(row["cpu_max"] == "400000/100000" and row["ram_bytes"] == 16 * 1024**3, name)
        check(row["checks"]["new_vm"] and all(row["checks"].values()), name)
        start, end = row["raw_start_us"], row["raw_end_us"]
        elapsed = row["monotonic_ms"] * 1000
        check(abs(end - start - elapsed) <= 50_000, name)
        check(-2000 <= elapsed - row.get("duration_s", s["duration_s"]) * 1_000_000 <= 2_000_000, name)
        check(turns[name][0] - 1_000_000 <= start < end <= turns[name][1] + 1_000_000, name)
        left = max(start, end - elapsed) + guard
        right = min(end, start + elapsed) - guard
        check((left, right) == (row["start_us"], row["end_us"]), name)
        probes[name] = (left, right)
    check(len(turns) == s["completed"] and len(probes) == s["valid"], code)
    check(len(probes) <= identity["distinct_boot_tags"] <= len(rows), code)
    check(peak(turns) == s["turns"] and peak(probes) == s["machines"], code)
    known.update(labels)
    result = s["machines"]
    print(f'{code}  •  tury {len(turns)}/{len(rows)}  •  odczyty {len(probes)}'
          f'  •  szczyt {result["peak"]}  •  {result["overlap_us"] / 1e6:.3f} s')
    return result["peak"]


def main():
    data = json.loads(Path(__file__).with_name("pomiary-limitu-maszyn.json").read_text(
        encoding="utf-8"))
    check(data["schema"] == 1 and data["model"] == "gpt-6-luna", "nagłówku")
    check(data["agents_per_machine"] == 1 and data["subagents"] == 0, "obsadzie")
    check(not data["dispatcher_included"] and data["window_guard_us"] == 1000, "metodzie")
    known, results = set(), []
    for batch in data["batches"]:
        time = datetime.fromisoformat(batch["summary"]["utc_start"].replace("Z", "+00:00"))
        check(time.date().isoformat() == data["date"], "dacie")
        results.append(verify(batch, known, data["window_guard_us"]))
    print(f"Liczba maszyn działających jednocześnie wyniosła co najmniej {max(results)}.")


if __name__ == "__main__":
    main()
