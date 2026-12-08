---
name: interrogate
description: Adversarial review where independent reviewers try to break a change or design, and only findings proven by running real code survive. Use for /interrogate, "adversarial review", "challenge this", "stress test this code", "find blind spots" or "tear this apart".
disable-model-invocation: true
license: MIT (see LICENSE)
---

# Interrogate

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings. Do not apply fixes.

## 1. Frame

**Scope.** Use what the user names. Otherwise use the branch's changes since its merge base with the base branch, plus everything uncommitted in the working tree (staged, unstaged and untracked files).

**Intent.** Restate in your own words what the change is meant to do and what problem it solves, from the user's message, the commit messages and the PR description. Show the restatement to the user. If the intent is unclear, ask before going further, because every finding is judged against it.

## 2. Snapshot and worktrees

Adversaries each get their own copy of the code, so their repro scripts never touch the user's tree or each other's.

Snapshot the working tree as a commit without changing the user's branch, index or files:

```bash
tmp_index=$(mktemp)
cp "$(git rev-parse --git-path index)" "$tmp_index"
GIT_INDEX_FILE="$tmp_index" git add -A
tree=$(GIT_INDEX_FILE="$tmp_index" git write-tree)
snap=$(git commit-tree "$tree" -p HEAD -m "interrogate snapshot")
rm "$tmp_index"
```

Create one detached worktree per adversary from the snapshot, outside the repo:

```bash
for n in 1 2 3; do git worktree add --detach "${TMPDIR:-/tmp}/interrogate-$n" "$snap"; done
```

## 3. Fan out

Spawn three adversaries in one message with the `Agent` tool (`subagent_type: "general-purpose"`). Use a different `model` for each when the tool offers more than one, because different models find different real bugs. Otherwise keep the session model. Give each adversary a different starting angle so they don't converge on the same bug:

1. **Inputs and contracts**: edge-case inputs, types, encodings, empty and huge values, and what callers and downstream readers assume.
2. **State and failure**: errors, retries, partial failure, concurrency, ordering, caching, and what happens on a second run.
3. **Integration**: config, environment, persisted data and wire formats, migrations, and code paths the diff doesn't show.

Give each adversary its worktree path, the scope, the intent, its angle, and this brief:

> Break this change. Work only inside your worktree at `<path>`. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repros in your worktree. Report each finding with a title, the exact command and the directory to run it from, the output it printed, and the output the intent requires. Leave out anything you did not run. That covers style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

## 4. Verify

For each finding, rerun its exact command yourself from the directory the adversary gave. Keep a finding only when the output shows the failure and the failure breaks the intent. Drop the rest, including findings whose command fails for an unrelated reason such as a missing dependency. Merge findings that share a root cause.

Adversaries find different failures, so the verdict keeps every verified finding, not one adversary's list.

## 5. Clean up

Before replying, copy any repro the user should keep into the reply or a path outside the worktrees, then remove the worktrees:

```bash
for n in 1 2 3; do git worktree remove --force "${TMPDIR:-/tmp}/interrogate-$n"; done
git worktree prune
```

The snapshot commit is unreferenced and git garbage-collects it later.

## Output

- **Intent**: the restatement.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and the adversaries that found it. Say "no verified findings" when none survive.
- **Dropped**: for each adversary, the count of dropped findings and why.

## Source

Adapted from [`cursor/plugins/harness/pstack/claude-code/skills/interrogate`](https://github.com/cursor/plugins/tree/ecaecf2a4bcdf75d2e0ebfcd3a20dcdbcb2320a8/harness/pstack/claude-code/skills/interrogate) by Lauren Tan, MIT license (see [LICENSE](LICENSE)). Changes in this port: rewritten to stand alone. Upstream runs on pstack's `arena` skill, a models file in `~/.cursor/rules`, Cursor subagent names and the `in-your-own-words` skill. This version inlines the intent restatement, snapshots the working tree with a temporary index and gives each adversary its own `git worktree`, spawns adversaries with Claude Code's `Agent` tool with a different model or angle each, and adds an explicit cleanup step. The verification rule and the output format are upstream's. The adversary brief is upstream's, with the worktree path and the run directory added.
