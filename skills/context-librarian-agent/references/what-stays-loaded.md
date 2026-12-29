# What stays in the loader

The loader is read in every session, so every line there costs tokens every time. A part is read only when its
topic comes up. Sort each section with these questions.

| Question | If yes |
|---|---|
| Must it work before the agent opens any other file? | Stay |
| Is it a safety rule, a "never" rule or an approval gate? | Stay |
| Is it a trigger word or a paste-handling rule? | Stay |
| Is it used in nearly every session? | Stay |
| Is it about one tool, one account, one project or one folder? | Move |
| Is it history, a worked example or a long explanation? | Move |

## Good pointer lines

A pointer is only useful if the agent knows when to follow it.

- Weak: "See tools.md."
- Better: "- Image tools: now lives in `ref-tools.md` (moved verbatim). Open it before any image work."

A small table at the top of the loader ("Before you do X, read part Y") works well when there are several parts.

## Files with no `##` headings or one giant section

The script splits at `##` only. Say so to the user before anything else.

- One giant `##` section with `###` subheadings inside: ask the user to promote the `###` topics to `##` in the real
  file first (a heading change only, no words changed), then measure again.
- No headings at all: ask the user to add `##` headings at topic breaks. Offer a list of suggested break points with
  line numbers. Do not insert headings yourself without their yes.
- Never split mid-paragraph to hit a size. If the file still cannot fit after a full split, report the smallest
  possible loader size and stop.

## Signs the split is wrong

- The agent keeps opening the same part in most sessions. Move that section back.
- A rule was broken because it lived in a part. It must fire first, so it belongs in the loader.

## The loader's byte cap

- Some tools load only the first part of an index file (about 24 KB is common) and drop the rest with no warning.
- Measure the index in bytes on every edit. Split into parts before the cap, and check that the last line still
  loads after the split.

## Shared notes folders

- In a shared or auto-committed notes folder, never write generic file names (README, updates, memory, handoff).
  Append to the shared log and give your own files a namespace.
- A write result that says "updated" when you meant "created" means you overwrote someone else's file.
- Write memory through the real path, not a symlinked config folder, which can ask for permission on every write.
