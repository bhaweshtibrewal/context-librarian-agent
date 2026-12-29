# Plan format

```json
{
  "parts": {
    "ref-tools.md": ["Image editor", "Video helper"],
    "ref-accounts.md": ["Cloud accounts"]
  },
  "pointer": "- {heading}: now lives in `{part}` (moved verbatim). Open it before {heading_lower} work."
}
```

- `parts` maps a part path (relative to the source file's folder) to the `##` headings that move into it.
- Headings are matched by their text after `## `. Each must match exactly one section.
- A heading may appear in one part only.
- `pointer` is optional. Placeholders: `{heading}`, `{heading_lower}`, `{part}`.
- A section runs from its `##` line to the next `##` line. Text before the first `##` always stays.
- `## ` lines inside code fences are not headings.

Each part starts with a title line. The title and every pointer are recorded as connecting lines in the manifest,
because they are the only new lines the split adds.

## Before and after loader (example)

Before (`CLAUDE.md`, 9,400 characters, loads every session):

```text
# Project rules
## Always
Use short sentences. Never push to main without tests.
## Release steps
...38 lines...
## Design tokens
...51 lines...
```

After (`CLAUDE.md`, 1,100 characters):

```text
# Project rules
## Always
Use short sentences. Never push to main without tests.
## Release steps
Moved word for word to `rules/release.md`. Read it before any release.
## Design tokens
Moved word for word to `rules/design.md`. Read it before any UI change.
```
