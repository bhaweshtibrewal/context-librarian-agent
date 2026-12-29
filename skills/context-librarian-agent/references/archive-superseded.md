# Archiving replaced rules word for word

A rule that a newer rule replaced still costs tokens every session and can confuse an agent. Move it out without
losing a word.

No script ships for this. The agent runs the steps itself and shows the plan before any change.

## The entry list

One entry per block:

```text
id:        A1
file:      the always-loaded file that holds the block
block:     the exact text, newlines included
why:       what replaced it and when
pointer:   the one line that stays in its place
```

## The run

1. **Plan first.** For each entry, count how often the exact block occurs in its file.
   - Once: ready.
   - Zero, and the pointer is there: already done.
   - Anything else: skipped, with the count, for a human to look at.
2. **Apply** (only after the user says yes). For each ready entry:
   - append the block to the archive file under a heading with the source file, the original line numbers, the date
     and the reason;
   - replace the block in the source with the pointer.
3. **Verify.** Every moved block appears in the archive exactly as it was. The source no longer holds it. Each
   pointer appears once.

## Rules

- Never shorten or reword a block while moving it.
- Back up each source file before the first change.
- Running the steps again is safe: finished entries stay finished and nothing is moved twice.
- Keep the archive outside any folder the tool loads automatically.
