# Guide to using these skills

This guide covers which skill to reach for, how to start it, and how the skills chain together for common jobs. To install them, see the [README](README.md#using-these-skills).

## How skills start

Skills start in one of two ways.

- **Automatic (17 skills).** Claude reads every installed skill's description and loads the matching one when your request fits. Saying "debug this", "grill me on this plan" or "audit my site" is enough. To force one, name it: "use the `diagnosing-bugs` skill".
- **By name only (6 skills).** These never load by themselves. Type the slash command in Claude Code.

| Command | What it does |
|---|---|
| `/tdd` | Writes a failing regression test before fixing a bug, when that's cheap |
| `/blast-radius` | Finds what a change could break outside the diff |
| `/interrogate` | Three adversaries try to break your change. Only proven findings survive |
| `/correct` | Turns a mistake agents keep repeating into a check that makes it impossible |
| `/handoff` | Writes a summary so a fresh session can pick up the work |
| `/unslop` | Cuts AI-sounding patterns from a piece of writing |

Claude Code also has built-in `/code-review`, `/security-review` and `/simplify` commands. The skills here are meant to complement them, not replace them.

## Find a skill by what you're doing

### Planning and deciding

| You want to | Use |
|---|---|
| Pressure-test a plan or design before building | `grilling` |
| Record a hard-to-reverse decision, or pin down project terms | `decisions-and-docs` |
| Write down the team's quality bar so agents can't lower it | `constraint-driven-development` |

### Building

| You want to | Use |
|---|---|
| Use a library or framework correctly for the version you have | `source-driven-development` |
| Build anything that touches user input, auth, personal data or third parties | `security-and-hardening` |
| Keep to good habits: small verifiable steps, idempotent operations, less code | `engineering-principles` |
| Get a human through manual setup (dashboards, API keys, CI secrets) | `wizard` |

### Fixing

| You want to | Use |
|---|---|
| Find the cause of a hard bug or a slowdown | `diagnosing-bugs` |
| Lock a bug fix in with a test | `/tdd` |
| Stop agents from repeating the same mistake | `/correct` |

### Reviewing before merge

| You want to | Use |
|---|---|
| Know what a change could break outside the diff | `/blast-radius` |
| Have independent reviewers try to break it, with proof | `/interrogate` |
| Check that the docs still match the code | `decisions-and-docs` (drift check) |

### Websites

| You want to | Use |
|---|---|
| A full quality check of a page or site | `web-quality-audit` |
| Faster loading | `web-performance`, `core-web-vitals` |
| Accessibility (WCAG 2.2) | `web-accessibility` |
| Search visibility | `web-seo` |
| Security headers, compatibility, modern practices | `web-best-practices` |

### Business and communication

| You want to | Use |
|---|---|
| Turn a call recording or transcript into CRM notes | `call-transcripts` |
| Turn a whiteboard photo into a Notion page | `whiteboard-to-notion` |
| Find prospects among the connections of given LinkedIn profiles | `linkedin-connection-prospector` |
| Make writing sound less AI-generated | `/unslop` |

### Between sessions

| You want to | Use |
|---|---|
| Hand unfinished work to a new session | `/handoff` |

## Common workflows

### Fix a bug

1. **`diagnosing-bugs`**: build a fast check that fails on the bug, reproduce it, then test ranked hypotheses.
2. **`/tdd`**: turn the minimal repro into a regression test that fails before the fix and passes after.
3. **`/blast-radius`**: before merging, check what else the fix could affect.
4. If agents caused the bug and could cause it again, **`/correct`**.

### Build a feature

1. **`grilling`**: settle the open decisions before writing code.
2. **`decisions-and-docs`**: record any decision that's hard to reverse as an ADR, and add new terms to `GLOSSARY.md`.
3. Build it. **`source-driven-development`** and **`security-and-hardening`** load as needed.
4. **`/interrogate`** or **`/blast-radius`** before merging, plus the built-in `/code-review`.

### Set up a project's guardrails

1. **`constraint-driven-development`**: agree on the quality bar and write it to `CONSTRAINTS.md`.
2. **`/correct`**: each time you correct an agent for the same thing twice, encode the fix as a lint, type or test.
3. **`decisions-and-docs`**: keep the glossary and ADRs that agents read before changing code.

### Improve a website

1. **`web-quality-audit`**: get the full picture across performance, accessibility, SEO and practices.
2. Use the focused skill for each area the audit flags: `core-web-vitals`, `web-performance`, `web-accessibility`, `web-seo` or `web-best-practices`.

### After a meeting

- Recording or transcript: **`call-transcripts`**.
- Photo of the whiteboard: **`whiteboard-to-notion`**.

## What each skill needs

Most technical skills need nothing beyond Claude Code and a git repo. These have extra requirements:

| Skill | Needs |
|---|---|
| `interrogate` | A git repo. It spawns three subagents, so it uses more tokens than a normal review |
| Web skills | A page you can load. They work best with the Chrome DevTools MCP server or the Lighthouse CLI. `web-quality-audit`'s script needs `jq`. Install all six together, because they link to each other |
| `constraint-driven-development` | Tools for the dimensions you pick, such as Semgrep or axe-core. Node, to run its bundled gate script |
| `call-transcripts` | The Notion connector, and your own Notion IDs in place of the placeholders in its Setup section. `openai-whisper` to transcribe audio |
| `whiteboard-to-notion` | The Notion connector, and code execution to render diagrams |
| `linkedin-connection-prospector` | A browser where you're signed in to LinkedIn. LinkedIn restricts automated use, so keep runs small |

The non-technical skills are written mainly for Claude.ai and the Claude desktop app, where the Notion connector and browser tools live. To use one there, zip its folder and upload it under *Settings → Capabilities → Skills*.

## Skills from other repos

Scott Robinson's [quad/vibes](https://github.com/quad/vibes) has four more: `fix-pr` (work through PR review comments), `multi-perspective-review`, `terseness-review` and `build-skill`. Install them from his repo; the commands are in the [README](README.md#related-skills-elsewhere).
