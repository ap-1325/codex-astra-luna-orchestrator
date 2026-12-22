#!/usr/bin/env python3
"""Measure a synchronized batch of one-shot commands on Linux. No model calls."""
import fcntl
import json
from pathlib import Path
import secrets
import select
import sys
import time

ROOT = Path(__file__).resolve().parent
LABELS = 'ABCDEFGHIJKLMNOPQRS'
WAIT_SECONDS = 180
IO_MODE = (ROOT / 'io-mode').is_file()
WORK = 60_000 if IO_MODE else 6_000_000


def publish(name, data):
    tmp = ROOT / (name + '.partial')
    with tmp.open('x') as out:
        json.dump(data, out)
    tmp.replace(ROOT / name)


def read(name):
    return json.loads((ROOT / name).read_text())


def await_condition(check, deadline):
    while not check():
        if time.monotonic() >= deadline:
            raise TimeoutError('barrier timed out')
        select.select([], [], [], 0.02)


def participate(label):
    with (ROOT / ('lock-' + label)).open('x') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        publish('arrived-' + label, time.monotonic_ns())
        await_condition(lambda: (ROOT / 'release').is_file(), time.monotonic() + WAIT_SECONDS)
        offset = read('release')[label]
        start = time.monotonic_ns()
        cpu = time.process_time_ns()
        value = sum((x + offset) % 1009 for x in range(WORK))
        if IO_MODE:
            publish('computed-' + label, True)
            await_condition(lambda: (ROOT / 'finish').is_file(), time.monotonic() + 60)
        cpu = time.process_time_ns() - cpu
        finish = time.monotonic_ns()
        publish('done-' + label, dict(start=start, end=finish, cpu=cpu, value=value))
        print(json.dumps(dict(label=label, completed=True)))


def coordinator():
    print('READY', flush=True)
    deadline = time.monotonic() + WAIT_SECONDS
    await_condition(lambda: (ROOT / 'requested').exists(), deadline)
    expected = read('requested')
    def pending():
        return [label for label in LABELS if (ROOT / ('arrived-' + label)).is_file()]
    try:
        await_condition(lambda: len(pending()) >= expected, min(deadline, time.monotonic() + 40))
    except TimeoutError:
        pass
    labels = pending()
    if not labels:
        raise RuntimeError('no live probes')
    held = 0
    for label in labels:
        with (ROOT / ('lock-' + label)).open('r') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                held += 1
    if held != len(labels):
        raise RuntimeError('a probe stopped before release')
    offsets = {label: secrets.randbelow(1009) for label in labels}
    ready = max(read('arrived-' + label) for label in labels)
    release = time.monotonic_ns()
    publish('release', offsets)
    print('PEERS', ''.join(labels), flush=True)
    if IO_MODE:
        await_condition(lambda: all((ROOT / ('computed-'+n)).is_file() for n in labels),
                        time.monotonic() + 60)
        publish('finish', True)
    await_condition(lambda: all((ROOT / ('done-'+n)).is_file() for n in labels),
                    time.monotonic() + 30)
    data = {}
    for label in labels:
        row = read('done-' + label)
        cycles, rest = divmod(WORK, 1009)
        expected_sum = cycles * (1008 * 1009 // 2) + sum((n + offsets[label]) % 1009 for n in range(rest))
        if row.pop('value') != expected_sum or not ready <= release <= row['start'] < row['end'] <= time.monotonic_ns():
            raise RuntimeError('invalid measurement')
        data[label] = row
    overlap = min(r['end'] for r in data.values()) - max(r['start'] for r in data.values())
    report = dict(peers=len(labels), held_locks=held, expected=expected, io_mode=IO_MODE,
                  ready_overlap_ms=round((release-ready)/1e6, 3),
                  work_overlap_ms=round(max(0,overlap)/1e6, 3), tasks={})
    for label, row in data.items():
        report['tasks'][label] = dict(label=label, start_ms=round((row['start']-release)/1e6, 3),
                                      end_ms=round((row['end']-release)/1e6, 3),
                                      cpu_ms=round(row['cpu']/1e6, 3))
    print(json.dumps(report), flush=True)
    if expected != len(labels) or overlap <= 0:
        raise SystemExit(3)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['server']:
        coordinator()
    elif len(args) == 1 and args[0] in set(LABELS):
        participate(args[0])
    elif len(args) == 2 and args[0] == 'GO' and 1 <= int(args[1]) <= len(LABELS):
        publish('requested', int(args[1]))
        print('Release requested')
    else:
        sys.exit('Usage: python3 probe.py server|[A-S]|GO EXPECTED_COUNT')
