# Skills

A collection of [Agent Skills](https://docs.anthropic.com/en/docs/agents-and-tools/agent-skills/overview) for Claude, split into two groups:

| Folder | What's in it |
|--------|--------------|
| [`technical/`](technical/) | Engineering and data skills: code, pipelines, analysis, tooling |
| [`non-technical/`](non-technical/) | Writing, research, planning, communication, business and operations |

## What is a skill?

A skill is a folder with a `SKILL.md` file: YAML frontmatter (`name`, `description`) followed by instructions. Claude reads the description to decide when to load the skill, then follows the instructions. A skill can also bundle scripts, references and templates.

## Using these skills

**Claude Code** — copy (or symlink) a skill folder into your skills directory:

```bash
# personal, available in every project
cp -r technical/my-skill ~/.claude/skills/

# or project-scoped
cp -r technical/my-skill /path/to/project/.claude/skills/
```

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

## License

[MIT](LICENSE)
