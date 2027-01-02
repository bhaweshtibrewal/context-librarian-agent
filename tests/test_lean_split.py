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


# Mistakes found on 2026-12-31: a split into the file's own folder overwrote the file and left no backup.
def _say(argv):
    err = io.StringIO()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
        rc = lean_split.main([str(a) for a in argv])
    return rc, err.getvalue()


def _doc(tmp, plan, doc=DOC):
    src = pathlib.Path(tmp) / "NOTES.md"
    src.write_bytes(doc if isinstance(doc, bytes) else doc.encode())
    (pathlib.Path(tmp) / "plan.json").write_text(json.dumps(plan))
    return src, pathlib.Path(tmp) / "plan.json"


def test_out_in_the_folder_of_the_file_is_refused():
    with tempfile.TemporaryDirectory() as tmp:
        src, plan = _doc(tmp, PLAN)
        for out in (tmp, tmp + "/x/..", tmp + "/."):
            rc, err = _say(["split", src, "--plan", plan, "--out", out])
            assert rc == 2 and "another folder" in err and src.read_text() == DOC, (out, err)
            assert not (src.parent / "original.md").exists()


def test_out_never_overwrites_other_files():
    with tempfile.TemporaryDirectory() as tmp:
        src, plan = _doc(tmp, PLAN)
        other = src.parent / "other"
        other.mkdir()
        (other / "original.md").write_text("mine")
        rc, err = _say(["split", src, "--plan", plan, "--out", other])
        assert rc == 2 and (other / "original.md").read_text() == "mine", err


def test_part_paths_stay_inside():
    heads = next(iter(PLAN["parts"].values()))
    for part in ("../../esc.md", "/tmp/esc.md", "a/../../esc.md", "..\\esc.md", "~/esc.md", "NOTES.md", "original.md", ""):
        with tempfile.TemporaryDirectory() as tmp:
            src, plan = _doc(tmp, dict(PLAN, parts={part: heads}))
            rc, err = _say(["split", src, "--plan", plan, "--out", src.parent / "stage"])
            assert rc == 2 and "refused" in err and not (src.parent / "stage").exists(), (part, err)


def test_apply_refuses_a_manifest_with_a_path_outside():
    with tempfile.TemporaryDirectory() as tmp:
        src, stage = setup(tmp)
        m = json.loads((stage / "manifest.json").read_text())
        m["files"]["parts"][0] = "../esc.md"
        (stage / "manifest.json").write_text(json.dumps(m))
        assert _say(["apply", "--manifest", stage / "manifest.json", "--yes"])[0] == 2 and src.read_text() == DOC


def test_windows_line_ends_stay():
    with tempfile.TemporaryDirectory() as tmp:
        src, plan = _doc(tmp, PLAN, DOC.replace("\n", "\r\n").encode())
        stage = src.parent / "stage"
        assert _say(["split", src, "--plan", plan, "--out", stage])[0] == 0
        assert _say(["verify", "--manifest", stage / "manifest.json"])[0] == 0
        assert _say(["apply", "--manifest", stage / "manifest.json", "--yes"])[0] == 0
        for f in [src] + [src.parent / p for p in PLAN["parts"]]:
            raw = f.read_bytes()
            assert raw.count(b"\n") == raw.count(b"\r\n") > 0, f
        assert next(src.parent.glob("NOTES.md.bak-*")).read_bytes() == DOC.replace("\n", "\r\n").encode()


def test_bad_plans_and_missing_files_are_one_line():
    for plan in (dict(PLAN, pointer="see {x}"), dict(PLAN, pointer="see {"), dict(PLAN, pointer="a\nb"), dict(PLAN, parts={}), [], {"parts": {"a.md": []}}):
        with tempfile.TemporaryDirectory() as tmp:
            src, p = _doc(tmp, plan)
            rc, err = _say(["split", src, "--plan", p, "--out", src.parent / "stage"])
            assert rc == 2 and err.count("\n") == 1 and not (src.parent / "stage").exists(), (plan, err)
    assert _say(["sections", "/no/such/file.md"])[0] == 2
    assert _say(["verify", "--manifest", "/no/such/manifest.json"])[0] == 2


def test_verify_fails_when_the_staged_original_was_changed():
    with tempfile.TemporaryDirectory() as tmp:
        src, stage = setup(tmp)
        (stage / "original.md").write_text("")
        assert _say(["verify", "--manifest", stage / "manifest.json"])[0] == 1


# Found by running the script on ordinary files on 2027-01-02.
def _heads(text):
    return [h for h, _, _ in lean_split.sections(text.splitlines())[1]]


def test_every_kind_of_code_fence_is_a_fence():
    assert _heads("## A\n~~~md\n## sample\n~~~\n## B") == ["A", "B"]
    assert _heads("## A\n````md\n```\n## sample\n```\n````\n## B") == ["A", "B"]
    assert _heads("## A\n```\n~~~\n```\n## B") == ["A", "B"]
    assert _heads("## A\n- step\n    ```sh\n    ## note\n    ```\n## B") == ["A", "B"]


def test_code_on_one_line_opens_no_fence():
    assert _heads("## A\n```npm test``` runs it\n## Never\nno push\n## C") == ["A", "Never", "C"]
    with tempfile.TemporaryDirectory() as tmp:
        src, plan = _doc(tmp, {"parts": {"a.md": ["A"]}}, "## A\n```npm test``` runs it\n## Never\nno push\n")
        assert _say(["split", src, "--plan", plan, "--out", src.parent / "stage"])[0] == 0
        assert "no push" in (src.parent / "stage" / "NOTES.md").read_text()


def test_a_manifest_of_something_else_is_no_earlier_split():
    with tempfile.TemporaryDirectory() as tmp:
        src, plan = _doc(tmp, PLAN)
        web = src.parent / "web"
        web.mkdir()
        for body in ('{"name": "My app"}', "[]", "not json"):
            (web / "manifest.json").write_text(body)
            rc, err = _say(["split", src, "--plan", plan, "--out", web])
            assert rc == 2 and "no earlier split" in err and (web / "manifest.json").read_text() == body, err


def test_a_second_split_keeps_files_the_first_one_did_not_write():
    with tempfile.TemporaryDirectory() as tmp:
        src, stage = setup(tmp)
        plan = src.parent / "plan.json"
        assert _say(["split", src, "--plan", plan, "--out", stage])[0] == 0
        (stage / "mine.md").write_text("mine")
        plan.write_text(json.dumps({"parts": {"mine.md": ["Style"]}}))
        rc, err = _say(["split", src, "--plan", plan, "--out", stage])
        assert rc == 2 and "mine.md" in err and (stage / "mine.md").read_text() == "mine", err


def test_a_cap_in_bytes_is_seen_when_letters_take_more_than_one():
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp, "N.md")
        src.write_bytes(("## A\n" + "नियम\n" * 100).encode())
        out = run(["sections", str(src), "--budget", "1000"])[1]
        assert "1305 bytes" in out and "305 over" in out, out
        assert "bytes" not in run(["sections", str(src), "--budget", "1305"])[1]
