# Worked example (invented)

A team's `AGENTS.md` is 31,000 characters. Their tool loads it every session and warns at 20,000. Every number below
is invented.

## 1. Measure

`python3 S/lean_split.py sections AGENTS.md --budget 8000`

```text
1,900  Always
3,200  Commit and push
9,800  Release steps
7,400  Design tokens
6,100  Database rules
2,600  Writing style
```

## 2. Decide

The user says "Always" and "Writing style" must work before anything is read. They stay. The other four move.

## 3. Plan

```json
{"parts": {"rules/release.md": ["Release steps", "Commit and push"],
           "rules/design.md": ["Design tokens"],
           "rules/database.md": ["Database rules"]}}
```

## 4. Split and verify

`python3 S/lean_split.py split AGENTS.md --plan plan.json --out stage/` then
`python3 S/lean_split.py verify --manifest stage/manifest.json` prints `PASS: 0 missing, 0 duplicated`.

## 5. Apply

The user reads the new loader (4,900 characters, with three pointer lines) and says yes. `apply` writes the files and
keeps `AGENTS.md.bak`. Before 31,000, after 4,900. Nothing was cut.
