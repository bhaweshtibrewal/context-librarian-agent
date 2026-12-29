"""Plain-assert tests for lean_split.py, on an invented instruction file in a temp folder."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "context-librarian-agent" / "scripts"))
import lean_split  # noqa: E402

DOC = """# Project notes

Always run the formatter before a commit.

## Build

Use the make target.
Never skip the lint step.

## Garden robot

The robot waters at dawn.
```
## not a heading inside a fence
```

## Weather API

Cache replies for ten minutes.
Use the sandbox key in tests.

## Style

Short sentences.
"""

PLAN = {"parts": {"ref-devices.md": ["Garden robot", "Weather API"]}}


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        rc = lean_split.main(argv)
    return rc, out.getvalue()


def setup(tmp):
    tmp = pathlib.Path(tmp)
    src = tmp / "NOTES.md"
    src.write_text(DOC, encoding="utf-8")
    plan = tmp / "plan.json"
    plan.write_text(json.dumps(PLAN), encoding="utf-8")
    stage = tmp / "stage"
    rc, _ = run(["split", str(src), "--plan", str(plan), "--out", str(stage)])
    assert rc == 0
    return src, stage


def test_split_round_trip_passes():
    with tempfile.TemporaryDirectory() as tmp:
        src, stage = setup(tmp)
        loader = (stage / "NOTES.md").read_text(encoding="utf-8")
        part = (stage / "ref-devices.md").read_text(encoding="utf-8")
        assert "The robot waters at dawn." not in loader and "The robot waters at dawn." in part
        assert "## Build" in loader and "## Style" in loader
        assert "now lives in `ref-devices.md`" in loader
        assert "## not a heading inside a fence" in part
        rc, out = run(["verify", "--manifest", str(stage / "manifest.json")])
        assert rc == 0 and "PASS" in out, out


def test_dropped_line_fails():
    with tempfile.TemporaryDirectory() as tmp:
        _, stage = setup(tmp)
        p = stage / "ref-devices.md"
        p.write_text(p.read_text(encoding="utf-8").replace("Use the sandbox key in tests.\n", ""), encoding="utf-8")
        rc, out = run(["verify", "--manifest", str(stage / "manifest.json")])
        assert rc == 1 and "MISSING" in out


def test_duplicated_line_fails():
    with tempfile.TemporaryDirectory() as tmp:
        _, stage = setup(tmp)
        p = stage / "NOTES.md"
        p.write_text(p.read_text(encoding="utf-8") + "Cache replies for ten minutes.\n", encoding="utf-8")
        rc, out = run(["verify", "--manifest", str(stage / "manifest.json")])
        assert rc == 1 and "EXTRA" in out


def test_unknown_heading_refused():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "N.md").write_text(DOC, encoding="utf-8")
        (tmp / "p.json").write_text(json.dumps({"parts": {"x.md": ["No such heading"]}}), encoding="utf-8")
        rc, _ = run(["split", str(tmp / "N.md"), "--plan", str(tmp / "p.json"), "--out", str(tmp / "s")])
        assert rc == 2


def test_apply_dry_run_then_yes_with_backup():
    with tempfile.TemporaryDirectory() as tmp:
        src, stage = setup(tmp)
        rc, out = run(["apply", "--manifest", str(stage / "manifest.json")])
        assert rc == 0 and "dry run" in out
        assert src.read_text(encoding="utf-8") == DOC
        rc, out = run(["apply", "--manifest", str(stage / "manifest.json"), "--yes"])
        assert rc == 0
        assert "The robot waters at dawn." not in src.read_text(encoding="utf-8")
        assert (src.parent / "ref-devices.md").exists()
        backups = list(src.parent.glob("NOTES.md.bak-*"))
        assert len(backups) == 1 and backups[0].read_text(encoding="utf-8") == DOC


def test_apply_refuses_changed_source():
    with tempfile.TemporaryDirectory() as tmp:
        src, stage = setup(tmp)
        src.write_text(DOC + "\nA new rule.\n", encoding="utf-8")
        rc, _ = run(["apply", "--manifest", str(stage / "manifest.json"), "--yes"])
        assert rc == 2
        assert not (src.parent / "ref-devices.md").exists()


def test_sections_lists_sizes():
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "N.md"
        p.write_text(DOC, encoding="utf-8")
        rc, out = run(["sections", str(p), "--budget", "50"])
        assert rc == 0 and "4 sections" in out and "over budget" in out
