import json
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

import main

HERE = Path(__file__).resolve().parent
JS = main.JS


def reference(rows):
    seen = set()
    out = []
    for r in rows:
        if r["id"] not in seen:
            seen.add(r["id"])
            out.append(r)
    return sorted(out, key=lambda r: r["id"])


def run_node(rows, node):
    p = subprocess.run(
        [node, "-e", JS],
        input=json.dumps(rows),
        text=True,
        capture_output=True,
    )
    if p.returncode != 0:
        raise AssertionError("node failed: " + p.stderr)
    return json.loads(p.stdout)


def cases():
    huge = 9007199254740991
    return [
        ("empty", []),
        ("negatives", [{"id": 5, "a": 1}, {"id": -3, "a": 2}, {"id": 0, "a": 3}, {"id": -10, "a": 4}]),
        ("dupes-diff-data", [{"id": 2, "v": "first", "n": {"x": 1}}, {"id": 1, "v": "one"}, {"id": 2, "v": "second", "n": {"x": 9}}, {"id": 2, "v": "third"}]),
        ("nested-extra", [{"id": 3, "name": "c", "meta": {"tags": ["a", "b"], "deep": {"k": [1, 2, {"z": True}]}}}, {"id": 1, "name": "a", "extra": None}, {"id": 2, "name": "b", "flag": False}]),
        ("id-zero", [{"id": 0, "x": "zero"}, {"id": 0, "x": "dup"}, {"id": -1, "x": "neg"}, {"id": 1, "x": "pos"}]),
        ("huge-safe", [{"id": huge, "tag": "max"}, {"id": -huge, "tag": "min"}, {"id": huge - 1, "tag": "max-1"}, {"id": 0, "tag": "zero"}, {"id": huge, "tag": "dup"}]),
        ("single", [{"id": 42, "only": {"field": [1, 2, 3]}}]),
    ]


def main_check():
    node = shutil.which("node")
    if not node:
        print("node NOT FOUND")
        return 1
    version = subprocess.run([node, "--version"], text=True, capture_output=True).stdout.strip()
    passed = 0
    total = 0
    for name, rows in cases():
        total += 1
        expected = reference(rows)
        got = run_node(rows, node)
        assert got == expected, f"{name}: expected {expected}, got {got}"
        passed += 1
    rng = random.Random(20261219)
    for i in range(200):
        total += 1
        rows = []
        for _ in range(rng.randint(0, 30)):
            rows.append({
                "id": rng.randint(-10**6, 10**6),
                "val": rng.randint(-1000, 1000),
                "nested": {"a": rng.choice([True, False, None, "s", 3]), "b": [rng.randint(0, 9)]},
            })
        expected = reference(rows)
        got = run_node(rows, node)
        assert got == expected, f"random {i}: mismatch"
        passed += 1
    # First-wins semantics explicitly
    rows = [{"id": 7, "k": "first"}, {"id": 7, "k": "second"}]
    got = run_node(rows, node)
    assert got == [{"id": 7, "k": "first"}]
    passed += 1
    total += 1
    text = (HERE / "output" / "entry.txt")
    out_entry = Path("/output/entry.txt")
    target = out_entry if out_entry.exists() else text
    disk = target.read_text(encoding="utf-8")
    assert disk == JS == (Path("/output/entry.txt").read_text(encoding="utf-8") if out_entry.exists() else JS)
    assert len(JS) == 251 and len(JS) <= 1000
    print(f"node {version}: {passed}/{total} passed; JS chars={len(JS)}; entry bytes={len(disk.encode())}")
    return 0


if __name__ == "__main__":
    sys.exit(main_check())
