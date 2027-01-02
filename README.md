<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Context Librarian Agent: Make a huge CLAUDE.md short without losing a single line. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Context Librarian: shrink your agent's rules without losing a line

AI agent skill for any AI assistant or agent.

<h3>Make a huge CLAUDE.md short without losing a single line.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.5" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/context-librarian-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of lean_split.py: it names the one rule deleted from a damaged split, then a clean split passes." width="100%"></picture></p>

</div>

**Context Librarian Agent** (job title: Context Librarian) is a free, open-source AI agent skill. It splits an always-loaded instruction file into a short loader plus topic parts word for word, then proves no line was lost or duplicated. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>See what takes the space</h3>

<img align="right" src="assets/row-1.svg" alt="See what takes the space: a captured run" width="470">

It lists every section by size and says how far over your budget the file is.

<br clear="all">

<h3>A pointer for every part</h3>

<img align="right" src="assets/row-2.svg" alt="A pointer for every part: a captured run" width="470">

The short file says which part to open and when. The split only writes to a staging folder until you say yes.

<br clear="all">

<h3>Rules that must load stay put</h3>

<img align="right" src="assets/row-3.svg" alt="Rules that must load stay put: quoted from the worked example" width="470">

Safety rules and anything needed from the first message stay in the short file. The rest moves by topic.

<br clear="all">

**What it won't do:** splitting long source documents into task cards or deciding where each fact should live (use the [Context Engineer Agent](https://github.com/bhaweshtibrewal/context-engineer-agent)) or rewording rules that cause mistakes (use the [AI Performance Coach Agent](https://github.com/bhaweshtibrewal/ai-performance-coach-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

1. Lists the `##` sections of a Markdown instruction file by size against a budget you choose.
2. Moves the sections you name into part files word for word. It leaves a one-line pointer for each.
3. Stages everything in a separate folder with a copy of the original and a manifest.
4. Proves with a line multiset that nothing went missing and nothing was duplicated. It does not see the order of the
   lines or a pointer that sends the reader to the wrong part.
5. Applies only on `--yes`, only if the source did not change and only after a backup.
6. Says plainly when a file has no `##` headings and asks for headings first, instead of cutting anywhere.
7. Adds a method (no script) for moving rules that newer rules replaced into an archive word for word, with source, lines, date and reason. It
   leaves a one-line pointer. Blocks that occur twice or not at all are skipped and reported.

It splits always-loaded instruction files only. Splitting long documents into task cards for several agents is the Context Engineer Agent.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/context-librarian-agent
cd context-librarian-agent/examples
python3 ../skills/context-librarian-agent/scripts/lean_split.py verify --manifest broken/manifest.json
python3 ../skills/context-librarian-agent/scripts/lean_split.py split AGENTS.md --plan plan.json --out stage
python3 ../skills/context-librarian-agent/scripts/lean_split.py verify --manifest stage/manifest.json
python3 ../skills/context-librarian-agent/scripts/lean_split.py sections AGENTS.md --budget 600
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/context-librarian-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only context-librarian-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

On first use in a project the skill sets itself up. It reads `.crew/profile.md` (shared by every crew member) and
`.crew/context-librarian-agent.md`, or detects what it can from your project and asks at most 5 short questions with suggested
defaults. It measures the files that load in every session, then asks your loader's byte cap and whether any notes folder is shared. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

## How it works

1. The skill is one folder: `skills/context-librarian-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown plus one standard-library Python script: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Work in short, plain sentences.
- Ask only what you need. If the user gave enough, go ahead and say what you assumed.
- Never invent facts, numbers or quotes.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "My CLAUDE.md is too long. Make it lean without cutting anything."
- "Our memory index is near its limit. Split it."
- "Only the general rules should load every session."
- "This rules file is eating the context window while nothing may be cut."

## Example prompts

```text
My CLAUDE.md loads in every project and it is getting big. Move the tool-specific sections into parts and prove nothing was lost.

Split AGENTS.md so the deployment and database notes live in their own files, then show me the new loader before you apply.

These three rules in CLAUDE.md were replaced last month. Move them to an archive word for word and leave pointers.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Context Librarian Agent is one folder in the open Agent Skills format (`skills/context-librarian-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/context-librarian-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install context-librarian-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/context-librarian-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only context-librarian-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/context-librarian-agent
mkdir -p ~/.agents/skills && cp -R context-librarian-agent/skills/context-librarian-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Context Librarian Agent?

Context Librarian Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It splits an always-loaded instruction file into a short loader plus topic parts word for word, then proves no line was lost or duplicated.

### Does Context Librarian Agent work with my AI assistant?

Yes. Context Librarian Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Context Librarian Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Context Librarian Agent installed?

Run `npx skills add bhaweshtibrewal/context-librarian-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Context Librarian Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install context-librarian-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/context-librarian-agent
/plugin install context-librarian-agent@context-librarian-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/context-librarian-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/context-librarian-agent
cp -R context-librarian-agent/skills/context-librarian-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/context-librarian-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/context-librarian-agent/SKILL.mdthe workflow (Agent Skills format)
AGENTS.md                         the same workflow for other agents
skills/context-librarian-agent/scripts/lean_split.py   sections, split, verify, apply
skills/context-librarian-agent/references/              what stays, plan format, verify method
tests/                            plain-assert tests (python3 tests/run_all.py)
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/context-librarian-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/context-librarian-agent/issues/new?template=agent-got-it-wrong.yml&agent=Context%20Librarian%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/context-librarian-agent/edit/main/skills/context-librarian-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Context Librarian Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
