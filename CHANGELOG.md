# Changelog

All notable changes to Context Librarian Agent are listed here. Versions follow semantic versioning.

## v0.5.5

- Fixed: a saved answer from `.crew/` won over an option that you typed in its short form. Typing the start of an option now counts the same as typing it in full.

## v0.5.4

- Fixed: `lean_split.py` knew only one kind of code fence. A `## ` line inside a `~~~` fence or inside a fence of four backticks
  was taken for a heading, so a split could cut a code example in two.
- Fixed: a line that starts with code in three backticks and goes on with text hid every heading after it. The next section, even one
  with "never" rules, moved out of the loader together with the one you named. Verify still said PASS, because no line was lost.
- Fixed: `split` took any `manifest.json` in the `--out` folder for an earlier split and wrote over the files there, also over the
  manifest of a web app. Only files that an earlier split wrote are replaced now.
- Fixed: `sections --budget` counts characters, but many limits count bytes. In Hindi or Chinese a file can be over such a limit and
  look fine. The script says it in one more line now.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Context Librarian: shrink your agent's rules without losing a line". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: `split` with `--out` set to the folder the file is in overwrote the file at once, and the copy called original.md was a copy of the new file, so there was no backup. That folder is refused now. The copy of the original is written first.
- Fixed: a part path with `..` or a leading slash was written outside the output folder. It is refused, in the plan and in a manifest.
- Fixed: `--out` overwrote files that had nothing to do with an earlier split.
- Fixed: `apply` changed Windows line ends in the whole file and verify still said PASS. Line ends stay as they are.
- Fixed: `apply` replaced the real file before the parts were in place. The parts are written first now.
- Fixed: an unknown word in the pointer text, a plan without headings and a missing file ended in a crash. Each is one line and exit code 2.
- `verify` fails when the staged copy of the original is not the file that was split.

## v0.5.0

- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.4.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.3.0

- Corrected the worked example to the real `sections` and `verify` output and the real backup name (`AGENTS.md.bak-<seconds>`).
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `context-librarian-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
