# Skills

A collection of [Agent Skills](https://docs.anthropic.com/en/docs/agents-and-tools/agent-skills/overview) for Claude, split into two groups:

| Folder | What's in it |
|--------|--------------|
| [`technical/`](technical/) | Engineering and data skills: code, pipelines, analysis, tooling |
| [`non-technical/`](non-technical/) | Writing, research, planning, communication, business and operations |

**New here?** Read the [guide](GUIDE.md): which skill to use for what, how to start each one, and how they chain together.

## What is a skill?

A skill is a folder with a `SKILL.md` file: YAML frontmatter (`name`, `description`) followed by instructions. Claude reads the description to decide when to load the skill, then follows the instructions. A skill can also bundle scripts, references and templates.

## Using these skills

**Claude Code** — clone the repo and run the install script:

```bash
git clone https://github.com/with-encore/skills.git
cd skills
./install.sh                  # everything, into ~/.claude/skills
./install.sh technical        # one group
./install.sh tdd wizard       # named skills
./install.sh --list           # see what's available
```

Options: `--link` symlinks instead of copying, so a `git pull` updates the installed skills. `--dest <project>/.claude/skills` installs for one project only. `--force` replaces skills that are already installed (otherwise they're skipped). Start a new Claude Code session afterwards to load them.

**Claude.ai / Claude desktop** — zip the skill folder and upload it under *Settings → Capabilities → Skills*.

## Adding a skill

1. Pick the folder: `technical/` or `non-technical/`.
2. Copy [`template/SKILL.md`](template/SKILL.md) into `<folder>/<skill-name>/SKILL.md`.
3. Use lowercase-hyphenated names, and make the folder name match `name:` in the frontmatter.
4. Write a specific `description` that says what the skill does and when to use it.
5. Add a row to that folder's README table.

## Porting a skill from another repo

Some skills here are adapted from other MIT-licensed collections. When porting one:

1. Only port from repos whose license allows it, and copy the upstream `LICENSE` file into the skill's folder.
2. Add `license: MIT (see LICENSE)` to the frontmatter and a `## Source` section at the end linking the upstream path at the exact commit, naming the author, and listing what you changed.
3. Make it stand alone: remove or rewrite references to skills that aren't in this repo, and replace other tools' terms (Cursor, Codex) with Claude's.
4. Drop other harnesses' config files, such as `agents/openai.yaml`.
5. Don't port what Claude Code already has built in (`/code-review`, `/security-review`, `/simplify`).

## Credits

Many of the skills here are adapted from, or built on ideas by, these people. Thank you for publishing your work openly.

| Creator | Original work | Skills here that use it |
|---|---|---|
| **Addy Osmani** | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `constraint-driven-development`, `decisions-and-docs` (with Matt Pocock), `security-and-hardening`, `source-driven-development` |
| **Addy Osmani** | [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) | `core-web-vitals`, `web-accessibility`, `web-best-practices`, `web-performance`, `web-quality-audit`, `web-seo` |
| **Matt Pocock** | [mattpocock/skills](https://github.com/mattpocock/skills) | `decisions-and-docs` (with Addy Osmani), `diagnosing-bugs`, `grilling`, `handoff`, `wizard`, and the bad-test patterns in `tdd` |
| **Lauren Tan** ([@poteto](https://github.com/poteto)) | pstack, in [cursor/plugins](https://github.com/cursor/plugins) | `blast-radius`, `correct`, `engineering-principles`, `interrogate`, `tdd`, `unslop` |
| **Excalidraw** | [excalidraw/excalidraw](https://github.com/excalidraw/excalidraw) | The diagram format and hand-drawn style that `whiteboard-to-notion` renders |

Each adapted skill keeps its original author's license in its own `LICENSE` file, and ends with a `## Source` section linking the exact upstream commit and listing what we changed.

## Related skills elsewhere

Skills we recommend that live in other repos. They aren't copied here, so install them from their source.

### Scott Robinson's [quad/vibes](https://github.com/quad/vibes)

| Skill | What it does |
|---|---|
| `fix-pr` | Works through a PR's unresolved review comments: triages each one, fixes valid ones with test-first commits, and posts replies only after you confirm |
| `multi-perspective-review` | Reviews a plan, doc, decision or code with several subagents holding deliberately different viewpoints, then merges their findings |
| `terseness-review` | Trims the comments, docstrings and commit messages in your own changes to what a reader can't get from the code |
| `build-skill` | Guides writing a new `SKILL.md`: pick its shape, and include only what the model would otherwise get wrong |

Install in Claude Code:

```
/plugin marketplace add quad/vibes
/plugin install fix-pr@vibes
```

## License

[MIT](LICENSE). Adapted skills remain under their original authors' copyright, as stated in each skill's `LICENSE` file.
