---
description: Check whether docs need updating for the current changes, then commit, merge upstream if needed, and push
argument-hint: "[optional commit message hint]"
---

Wrap up the current work in this repo: bring the docs up to date, commit, integrate the remote branch and push.

Context:

- Branch and status: !`git status -sb`
- Changes since the last commit: !`git diff HEAD --stat`
- Untracked files: !`git ls-files --others --exclude-standard`
- Commits not yet pushed: !`git log --oneline @{u}..HEAD 2>/dev/null || echo "(no upstream)"`

## 1. Check the docs

Read the full diff (`git diff HEAD` plus the untracked files) and decide, for each file below, whether these changes make it out of date. Only change what the diff makes wrong or incomplete. Don't polish unrelated text.

- `CLAUDE.md`: layout table, "How the pieces connect", environment and commands, conventions, capstone notes (for example a new top-level folder, a new script naming pattern, a new dependency, `capstone/runs/` getting gitignored).
- `README.md`: anything it says about the layout, setup or progress.
- `lab-notebook.md`: the sample-points table must match the `LandUse` instances in `places.py` (the `id` column is `LandUse.id`, the last column is the `places.py` name). New points follow `MT_<Class>_<Location>`.
- `requirements.txt`: new third-party imports in `scripts/`, `notebooks/`, `lib/` or `capstone/` need an entry. Never change the `geotessera==0.11.1` pin.
- `.gitignore`: new generated or downloaded folders.
- `commands.md` is the user's personal cheat sheet: suggest additions, don't edit it.
- `docs/`: never edit. If the change contradicts `docs/tessera_learning_path.md`, mention it instead.

Make the needed doc edits, then list in one short line each what you changed and why. If nothing needs changing, say so in one line.

## 2. Commit

- Stage the changed and untracked files that belong to this work. If an untracked file's purpose is unclear, ask before adding it. Never stage `.env`, secrets, `data/`, `outputs/` or other large generated files.
- Write a concise imperative commit message in the style of `git log --oneline -10` (short summary line, optional body). Use $ARGUMENTS as a hint if given.
- If there is nothing to commit and nothing unpushed, stop and say so.

## 3. Merge if necessary

- `git fetch origin`.
- If the current branch has no upstream, skip to step 4 (push with `-u`).
- If the upstream has commits the local branch lacks, merge them with `git merge @{u}` (no rebase). On conflicts, stop, list the conflicting files and ask how to resolve them: don't resolve non-trivial conflicts on your own.

## 4. Push

- `git push` (or `git push -u origin <branch>` when there is no upstream). Never force-push, never push to a branch other than the current one, and don't merge into `main` unless the user asks in this conversation.

Finish with a short report: docs updated, commit hash and message, whether a merge happened, and what was pushed where.
