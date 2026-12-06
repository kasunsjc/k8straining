---
name: validate-training-changes
description: Validate changes to Kubernetes training YAML, Bicep, executable shell scripts, and GitHub Actions without deploying infrastructure.
---

# Validate training changes

Follow `.github/VALIDATION.md` to check the branch diff locally. YAML checks
syntax rather than Kubernetes schemas so custom resources, legacy APIs, and
non-Kubernetes configuration remain usable. Bicep compilation does not deploy.
ShellCheck applies to shell scripts with a shebang, not command collections.
GitHub Actions workflow changes are also checked with actionlint.

Inspect failures instead of suppressing them. If an intentionally invalid
example requires an exception, describe its teaching purpose and add a narrow,
reviewable exception as documented; never exempt an entire directory or
workflow configuration.
