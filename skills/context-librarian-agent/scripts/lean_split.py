#!/usr/bin/env python3
"""Context Librarian Agent: move whole `##` sections of a Markdown file into part files word for word. Then prove it.

Subcommands:
  sections FILE [--budget N]          list the `##` sections by size, so you can choose what moves
  split FILE --plan PLAN --out DIR    write the short loader, the parts and a manifest into DIR (never touches FILE)
  verify --manifest DIR/manifest.json prove: original non-blank lines == new non-blank lines minus the declared
                                      connecting lines (as multisets). Exit 1 on any missing or duplicated line.
  apply --manifest DIR/manifest.json [--yes]
                                      copy the staged files over the real ones. Dry run unless --yes. Refuses if
                                      the source changed since the split. Backs up the source first.

PLAN is JSON: {"parts": {"tools.md": ["Heading one", "Heading two"]},
               "pointer": "- {heading}: now lives in `{part}` (moved verbatim). Open it before {heading_lower} work."}
Headings are matched by their text after "## ". Part paths are relative to the source file's folder.
Standard library only. Nothing is ever trimmed: a line is either kept, moved or declared as connecting. Line ends stay as
they are.
What verify does not see: the order of the lines, blank lines and whether a pointer sends the reader to the right part.
Exit codes: 0 done, 1 verify failed, 2 refused or nothing could be read.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

DEFAULT_POINTER = "- {heading}: now lives in `{part}` (moved verbatim)."


class Refused(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_lines(path):
    with open(path, encoding="utf-8", newline="") as fh:
        text = fh.read()
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def safe_part(part):
    """A part name that stays below its folder. A name with .., a drive or a leading slash is refused."""
    text = str(part).replace("\\", "/")
    if not text.strip() or text.startswith(("/", "~")) or ":" in text or ".." in text.split("/") or text.endswith("/"):
        raise Refused(f"part path must stay inside the folder, without .. or a leading slash: {part}")
    return str(Path(text))


def fence_after(line, fence):
    """The open code fence after this line ("" when none is open). Only a bare fence of the same sign and at least its length closes it."""
    text = line.strip()
    run = text[:len(text) - len(text.lstrip(text[0]))] if text and text[0] in "`~" else ""
    if fence:
        return "" if run == text and run[:1] == fence[0] and len(run) >= len(fence) else fence
    return run if len(run) >= 3 and not (run[0] == "`" and "`" in text[len(run):]) else ""


def sections(lines):
    """Return (preamble_end, [(heading_text, start, end)]) for `##` headings outside code fences."""
    heads, fence = [], ""
    for i, line in enumerate(lines):
        before, fence = fence, fence_after(line, fence)
        if not before and not fence and line.startswith("## "):
            heads.append((line[3:].strip(), i))
    out = []
    for k, (text, start) in enumerate(heads):
        end = heads[k + 1][1] if k + 1 < len(heads) else len(lines)
        out.append((text, start, end))
    return (heads[0][1] if heads else len(lines)), out


def nonblank(lines):
    return Counter(line for line in lines if line.strip())


def cmd_sections(args):
    lines = read_lines(args.file)
    if not any(line.strip() for line in lines):
        raise Refused(f"{args.file} is empty: nothing to list")
    pre, secs = sections(lines)
    total = sum(len(line) + 1 for line in lines)
    print(f"file: {total} chars, {len(lines)} lines, {len(secs)} sections, preamble {pre} lines")
    for text, start, end in sorted(secs, key=lambda s: -sum(len(x) + 1 for x in lines[s[1]:s[2]])):
        size = sum(len(x) + 1 for x in lines[start:end])
        print(f"{size:>8} chars  {end - start:>4} lines  ## {text}")
    if args.budget and total > args.budget:
        print(f"over budget by {total - args.budget} chars: move the largest topic-only sections first")
    size = sum(len(line.encode("utf-8")) + 1 for line in lines)
    if args.budget and size > max(args.budget, total):
        print(f"the file is {size} bytes: {size - args.budget} over if your limit counts bytes")
    return 0


def earlier_split(out):
    """The files an earlier split wrote into this folder. None of them when its manifest is missing or belongs to something else."""
    try:
        m, _ = load_manifest(out / "manifest.json")
    except (OSError, ValueError, Refused):
        return set()
    return {out / "manifest.json"} | {out / name for name in m["files"]["parts"] + [m["files"]["loader"], m["original_copy"]]}


def cmd_split(args):
    src = Path(args.file).resolve()
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    if not isinstance(plan, dict) or not isinstance(plan.get("parts"), dict) or not any(plan["parts"].values()):
        raise Refused(f"the plan {args.plan} names no heading to move")
    for part, heads in plan["parts"].items():
        if not isinstance(heads, list) or not heads:
            raise Refused(f"the plan needs a list of headings for {part}")
    pointer = plan.get("pointer", DEFAULT_POINTER)
    try:
        sample = pointer.format(heading="x", heading_lower="x", part="x")
    except (KeyError, IndexError, ValueError, AttributeError) as exc:
        raise Refused(f"the pointer text of the plan cannot be used ({exc}): only {{heading}}, {{heading_lower}} and {{part}} work")
    if not sample.strip() or "\n" in sample:
        raise Refused("the pointer text of the plan must be one line that is not empty")
    lines = read_lines(src)
    end_mark = "\r" if sum(line.endswith("\r") for line in lines) * 2 > len(lines) else ""
    _, secs = sections(lines)
    by_text = {}
    for text, start, end in secs:
        by_text.setdefault(text, []).append((start, end))
    where = {}
    for part, heads in plan.get("parts", {}).items():
        for h in heads:
            hits = by_text.get(h, [])
            if len(hits) != 1:
                print(f"plan heading matches {len(hits)} sections (need exactly 1): {h}", file=sys.stderr)
                return 2
            if h in where:
                print(f"heading planned for two parts: {h}", file=sys.stderr)
                return 2
            where[h] = part
    out = Path(args.out)
    if out.resolve() == src.parent:
        raise Refused("--out must be another folder than the one the file is in: the staged copy would overwrite the file")
    names = {src.name.lower(), "original.md", "manifest.json"}
    for part in plan["parts"]:
        low = safe_part(part).lower()
        if low in names:
            raise Refused(f"part name is used twice or is reserved: {part}")
        names.add(low)
    here = [out / src.name, out / "original.md", out / "manifest.json"] + [out / safe_part(p) for p in plan["parts"]]
    inputs = {src, Path(args.plan).resolve()}
    for dest in here:
        if dest.resolve() in inputs:
            raise Refused(f"--out would overwrite {dest}")
    taken = [str(d) for d in here if d.exists() and d not in earlier_split(out)]
    if taken:
        raise Refused("--out holds files that are no earlier split: " + ", ".join(taken))
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, out / "original.md")  # first the copy, then everything else
    loader, parts, connecting = [], {p: [] for p in plan.get("parts", {})}, []
    i = 0
    starts = {start: (text, end) for text, start, end in secs}
    while i < len(lines):
        if i in starts and starts[i][0] in where:
            text, end = starts[i]
            part = where[text]
            line = pointer.format(heading=text, heading_lower=text.lower(), part=part) + end_mark
            loader.append(line)
            connecting.append(line)
            parts[part].extend(lines[i:end])
            i = end
        else:
            loader.append(lines[i])
            i += 1
    files = {"loader": src.name, "parts": []}
    write_text(out / src.name, "\n".join(loader) + "\n")
    for part, body in parts.items():
        title = f"# {Path(part).stem}: moved word for word from {src.name}" + end_mark
        connecting.append(title)
        dest = out / part
        dest.parent.mkdir(parents=True, exist_ok=True)
        write_text(dest, "\n".join([title, end_mark] + body) + "\n")
        files["parts"].append(part)
    manifest = {"source": str(src), "source_sha256": sha(src), "original_copy": "original.md",
                "files": files, "connecting": connecting}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    before = sum(len(x) + 1 for x in lines)
    after = sum(len(x) + 1 for x in loader)
    print(f"staged in {out}: loader {after} chars (was {before}), {len(parts)} part(s), "
          f"{len(connecting)} connecting line(s). Next: verify, then apply --yes.")
    return 0


def load_manifest(path):
    path = Path(path)
    m = json.loads(path.read_text(encoding="utf-8"))
    try:
        for part in m["files"]["parts"] + [m["files"]["loader"], m["original_copy"]]:
            safe_part(part)
        m["source"], m["source_sha256"], m["connecting"]
    except (KeyError, TypeError):
        raise Refused(f"{path} is not a manifest of this script")
    return m, path.parent


def verify_counts(original_files, new_files, connecting):
    o, n = Counter(), Counter()
    for f in original_files:
        o += nonblank(read_lines(f))
    for f in new_files:
        n += nonblank(read_lines(f))
    conn = Counter(line for line in connecting if line.strip())
    not_found = conn - n
    rest = n - conn
    lost, added = o - rest, rest - o
    return {"missing": lost, "extra": added, "not_found": not_found,
            "original": sum(o.values()), "new": sum(n.values())}


def cmd_verify(args):
    m, base = load_manifest(args.manifest)
    news = [base / m["files"]["loader"]] + [base / p for p in m["files"]["parts"]]
    if sha(base / m["original_copy"]) != m["source_sha256"]:
        print(f"{m['original_copy']} is not the file that was split: its content changed")
        print("FAIL")
        return 1
    r = verify_counts([base / m["original_copy"]], news, m["connecting"])
    if not r["original"]:
        raise Refused(f"{m['original_copy']} is empty: nothing was compared")
    print(f"original {r['original']} non-blank lines -> new {r['new']}; connecting {len(m['connecting'])}; "
          f"missing {sum(r['missing'].values())}; extra or duplicated {sum(r['extra'].values())}; "
          f"declared but not found {sum(r['not_found'].values())}")
    for label in ("missing", "extra", "not_found"):
        for line in list(r[label])[:5]:
            print(f"  {label.upper()}: {line[:100]}")
    ok = not (r["missing"] or r["extra"] or r["not_found"])
    print({True: "PASS", False: "FAIL"}[ok])
    return 0 if ok else 1


def cmd_apply(args):
    m, base = load_manifest(args.manifest)
    src = Path(m["source"])
    if not src.exists() or sha(src) != m["source_sha256"]:
        print("source changed since the split: run split again on the current file", file=sys.stderr)
        return 2
    if cmd_verify(argparse.Namespace(manifest=args.manifest)) != 0:
        print("verify failed: nothing applied", file=sys.stderr)
        return 1
    targets = [(base / m["files"]["loader"], src)] + [(base / p, src.parent / p) for p in m["files"]["parts"]]
    for _, dest in targets[1:]:
        if dest.exists():
            print(f"part already exists, refusing to overwrite: {dest.name}", file=sys.stderr)
            return 2
    for staged, dest in targets:
        print(f"{'write' if args.yes else 'would write'}: {dest}")
    if not args.yes:
        print("dry run: add --yes to apply")
        return 0
    backup = src.with_name(src.name + ".bak-" + str(int(time.time())))
    shutil.copy2(src, backup)
    for staged, dest in targets[1:] + targets[:1]:  # the parts first: the real file changes only when they are all there
        dest.parent.mkdir(parents=True, exist_ok=True)
        # write in place so a symlinked target keeps its link
        dest.write_bytes(staged.read_bytes())
    print(f"applied. backup: {backup.name}")
    return 0


# Self-setup: project facts from .crew/ (a flag you type wins, then the saved key, then the built-in default).
CREW_SLUG = "context-librarian-agent"
CREW_KEYS = {'index_byte_cap': ('--budget', 'sections')}


def _read_crew_keys(path):
    """Read `key: value` lines above the first `## ` heading of a .crew/ file. Missing file: no keys."""
    import re as _re
    keys = {}
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return keys
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = _re.match(r"^\s*(?:[-*]\s+)?([A-Za-z0-9_]+):\s*(.+?)\s*$", line)
        if m:
            keys[m.group(1).lower()] = m.group(2)
    return keys


def _with_crew_profile(argv):
    """Take out --profile PATH (default .crew/profile.md) and fill flags the user did not type from the saved keys."""
    import os as _os
    path, rest, i = _os.path.join(".crew", "profile.md"), [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--profile" and i + 1 < len(argv):
            path, i = argv[i + 1], i + 2
            continue
        if a.startswith("--profile="):
            path, i = a.split("=", 1)[1], i + 1
            continue
        rest.append(a)
        i += 1
    keys = _read_crew_keys(path)
    keys.update(_read_crew_keys(_os.path.join(_os.path.dirname(path) or ".", CREW_SLUG + ".md")))
    for key, (flag, sub) in CREW_KEYS.items():
        if key not in keys or (sub and sub not in rest) or "-h" in rest or "--help" in rest:
            continue
        if any(len(x) > 2 and flag.startswith(x.split("=")[0]) for x in rest):
            continue
        rest += [flag, keys[key]]
    return rest


def main(argv=None):
    argv = _with_crew_profile(sys.argv[1:] if argv is None else list(argv))
    ap = argparse.ArgumentParser(description="Split a Markdown file into a loader plus parts, word for word.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sections")
    s.add_argument("file")
    s.add_argument("--budget", type=int, default=int(os.environ.get("LEAN_SPLIT_BUDGET", "0")))
    s = sub.add_parser("split")
    s.add_argument("file")
    s.add_argument("--plan", required=True)
    s.add_argument("--out", required=True)
    s = sub.add_parser("verify")
    s.add_argument("--manifest", required=True)
    s = sub.add_parser("apply")
    s.add_argument("--manifest", required=True)
    s.add_argument("--yes", action="store_true")
    args = ap.parse_args(argv)
    try:
        return {"sections": cmd_sections, "split": cmd_split, "verify": cmd_verify, "apply": cmd_apply}[args.cmd](args)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
    except (OSError, ValueError) as exc:
        print(f"nothing done, a file could not be read: {exc}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
