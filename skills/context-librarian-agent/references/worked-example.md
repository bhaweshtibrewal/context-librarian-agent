# Worked example (invented)

A team's `AGENTS.md` is about 31,000 characters. Their tool loads it every session and warns at 20,000. Every number below
is invented.

## 1. Measure

`python3 S/lean_split.py sections AGENTS.md --budget 8000`

```text
file: 31143 chars, 599 lines, 6 sections, preamble 2 lines
    9846 chars   186 lines  ## Release steps
    7416 chars   141 lines  ## Design tokens
    6126 chars   115 lines  ## Database rules
    3201 chars    60 lines  ## Commit and push
    2606 chars    51 lines  ## Writing style
    1934 chars    44 lines  ## Always
over budget by 23143 chars: move the largest topic-only sections first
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
`python3 S/lean_split.py verify --manifest stage/manifest.json` prints a count line (`... missing 0; extra or duplicated 0; declared but not found 0`) and then `PASS`.

## 5. Apply

The user reads the new loader (4,825 characters, with three pointer lines) and says yes. `apply` writes the files and
keeps a backup named `AGENTS.md.bak-<seconds>` (the Unix time of the run). Before 31,143, after 4,825. Nothing was cut.
