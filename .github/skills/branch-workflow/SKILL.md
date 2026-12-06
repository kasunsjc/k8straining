---
name: branch-workflow
description: Prepare a separate feature branch before changing files in this Kubernetes training repository.
---

# Branch workflow

Before editing, inspect the worktree and current branch with `git status --short
--branch`. Create a new, descriptively named feature branch before making
changes. Preserve unrelated work already present in the worktree. Keep changes
focused, and run the relevant checks in `.github/VALIDATION.md`.

The default branch is `master`; do not commit to it directly. Commit, push, or
open a pull request only when requested, and use `master` as the PR base.
