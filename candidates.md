# JSON Cleanup Sprint

## Round 1 — Draft

```js
const fs = require('fs');
const rows = JSON.parse(fs.readFileSync(0, 'utf8'));
const seen = new Set();
const out = [];
for (const row of rows) {
  if (seen.has(row.id)) continue;
  seen.add(row.id);
  out.push(row);
}
out.sort((a, b) => a.id - b.id);
process.stdout.write(JSON.stringify(out));
```

| Edge case | Draft behavior |
|---|---|
| Empty array `[]` | Loop, sort, and stringify all no-op; prints `[]`. |
| Negative ids | Numeric subtraction sorts negatives below positive ids in ascending order. |
| Duplicate ids, different data | `seen.has` runs before insertion, so the first record is kept and later ones are skipped. |
| Extra nested fields | Whole record objects are pushed untouched; all nested fields survive `JSON.stringify`. |
| `id: 0` | `Set` contains/checks numeric `0`; record is kept once like any other id. |
| Huge safe integers | `JSON.parse` reads safe integers exactly, but `a.id - b.id` can exceed the safe-integer range and lose integer precision (sign still survives in IEEE-754). |
| Single record | One record pushed; sort is a no-op; prints a one-element array. |

## Round 2 — Judge Critique

- **Correctness trap:** `(a, b) => a.id - b.id` can produce a difference
  outside the safe-integer range for extreme safe-integer ids (e.g.
  `9007199254740991 - (-9007199254740991)`), losing exactness in IEEE-754.
  The sign survives there, but a comparison comparator (`<` / `>`) is
  exact and obviously overflow-free.
- **Correctness check:** `fs.readFileSync(0, 'utf8')` consumes all of stdin
  including large multi-chunk input, so no truncation risk. First-wins
  dedupe with a `Set` is one pass; records are never mutated, so every
  field (including nested objects) is preserved.
- **Efficiency:** O(n) dedupe + O(n log n) sort is optimal; no repeated
  scans or `find`/`some` lookups.
- **Clarity:** The revised code reads top-to-bottom; `continue` early-exit
  is clear. Emitting JSON via `console.log` adds only an ignorable trailing
  newline and is idiomatic.
- **Minor:** JS object key order preserves parsed order except for
  integer-like keys reordered by the JS engine itself; unavoidable with
  `JSON.parse`/`JSON.stringify` and parsed-JSON equality is unaffected.

Revised version:

```js
const fs = require('fs');
const rows = JSON.parse(fs.readFileSync(0, 'utf8'));
const seen = new Set();
const out = [];
for (const row of rows) {
  if (seen.has(row.id)) continue;
  seen.add(row.id);
  out.push(row);
}
out.sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
console.log(JSON.stringify(out));
```

## Round 3 — Final Polish

Compacted declarations and the overflow-free comparator; behavior unchanged.

Final code (251 characters):

```js
const fs=require('fs');
const rows=JSON.parse(fs.readFileSync(0,'utf8'));
const seen=new Set(),out=[];
for(const r of rows)if(!seen.has(r.id)){seen.add(r.id);out.push(r);}
out.sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
console.log(JSON.stringify(out));
```

Character count: 251 (<= 1000). Each line ends with `\n`.

## Final Verification Pass

Verified after running `main.py` and `verify.py` (output: `node v24.22.1: 208/208 passed; JS chars=251; entry bytes=251`):

- One text, 1..1000 chars, at `/output/entry.txt`: **PASS** — file exists, 251 bytes; matches `main.JS` exactly.
- Node.js 22 program, stdlib only: **PASS** — only `require('fs')` used; tested on node v24.22.1.
- Reads JSON array from stdin: **PASS** — `JSON.parse(fs.readFileSync(0,'utf8'))`.
- Keeps first record per id: **PASS** — `Set` check before insert; explicit duplicate test and random suites pass.
- Sorts ascending numeric id, negatives handled numerically: **PASS** — negatives edge case and random negative ids pass.
- Overflow-safe comparator: **PASS** — uses `<`/`>` comparator, no `a.id - b.id` subtraction; huge-safe edge case (`±9007199254740991`, `9007199254740990`) passes.
- Every field preserved, parsed field order: **PASS** — records untouched; nested/extra fields and mixed-type values compare equal after `json.loads`.
- Empty array allowed: **PASS** — outputs `[]`.
- Single record, id 0: **PASS**.
- `main.py` stdlib only, writes `/output/entry.txt` (creates dir, local `output/` fallback), prints JS: **PASS** — imports only `os`; writes and prints.
- `verify.py` extracts JS from `main.py`, runs edge cases + 200 random arrays vs Python reference, asserts exact JSON equality and first-wins: **PASS** — 208/208 passed.
- `candidates.md` has three explicit rounds with Round 1 edge-case table: **PASS**.
