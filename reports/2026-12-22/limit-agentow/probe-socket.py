#!/usr/bin/env python3
"""Measure concurrent local processes of separately invoked agents on Linux.
Run in a private, empty directory. No network service, API or model calls.
"""
import json
import os
import secrets
import socket
import struct
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = str(HERE / 'probe.sock')
LABELS = 'ABCDEF'
TIMEOUT = 180


def reply(data):
    return json.dumps(data).encode()


def receive(conn):
    data = conn.recv(4096)
    if not data:
        raise RuntimeError('peer disconnected')
    return json.loads(data)


def client(label):
    if label not in set(LABELS) | {'GO'}:
        raise ValueError('invalid label')
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as conn:
        conn.settimeout(TIMEOUT)
        conn.connect(SERVER)
        conn.sendall(reply({'label': label, 'pid': os.getpid()}))
        challenge = receive(conn)
        if label == 'GO':
            print(challenge)
            return
        start = time.monotonic_ns()
        cpu = time.process_time_ns()
        value = sum((x + challenge['offset']) % 1009 for x in range(6_000_000))
        cpu = time.process_time_ns() - cpu
        finish = time.monotonic_ns()
        conn.sendall(reply({'start': start, 'end': finish, 'cpu': cpu, 'value': value}))
        print(json.dumps(receive(conn)))


def coordinator():
    peers = {}
    pids = set()
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as listener:
        listener.bind(SERVER)
        listener.listen(8)
        print('READY', flush=True)
        deadline = time.monotonic() + TIMEOUT
        try:
            while True:
                listener.settimeout(max(0.1, deadline - time.monotonic()))
                conn, _ = listener.accept()
                conn.settimeout(8)
                msg = receive(conn)
                pid, uid, _ = struct.unpack('3i', conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
                if uid != os.getuid() or pid != msg['pid'] or pid in pids:
                    raise RuntimeError('peer credentials mismatch')
                label = msg['label']
                if label == 'GO':
                    conn.sendall(reply({'released': sorted(peers)}))
                    conn.close()
                    break
                if label not in set(LABELS) or label in peers:
                    raise RuntimeError('duplicate label')
                peers[label] = (conn, time.monotonic_ns())
                pids.add(pid)
                print('PEERS', ''.join(sorted(peers)), flush=True)
            if not peers:
                raise RuntimeError('no peers')
            jobs = {}
            release = time.monotonic_ns()
            for name, (conn, _) in peers.items():
                jobs[name] = offset = secrets.randbelow(1009)
                conn.sendall(reply({'offset': offset}))
            data = {}
            for name, (conn, _) in peers.items():
                result = receive(conn)
                cycles, rest = divmod(6_000_000, 1009)
                expected = cycles * (1008 * 1009 // 2) + sum((n + jobs[name]) % 1009 for n in range(rest))
                if result.pop('value') != expected or not release <= result['start'] < result['end'] <= time.monotonic_ns():
                    raise RuntimeError('invalid measurement')
                data[name] = result
            overlap = min(r['end'] for r in data.values()) - max(r['start'] for r in data.values())
            report = dict(peers=len(peers), distinct_local_processes=len(pids),
                          ready_overlap_ms=round((release-max(ts for _, ts in peers.values()))/1e6,3),
                          work_overlap_ms=round(max(0,overlap)/1e6,3), tasks={})
            for name, (conn, _) in sorted(peers.items()):
                r = data[name]
                record = dict(label=name, start_ms=round((r['start']-release)/1e6,3),
                              end_ms=round((r['end']-release)/1e6,3), cpu_ms=round(r['cpu']/1e6,3))
                report['tasks'][name] = record
                conn.sendall(reply(record))
            print(json.dumps(report), flush=True)
        finally:
            for conn, _ in peers.values():
                conn.close()
            Path(SERVER).unlink(missing_ok=True)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 probe.py server|A|B|C|D|E|F|GO')
    if sys.argv[1] == 'server':
        coordinator()
    else:
        client(sys.argv[1])
