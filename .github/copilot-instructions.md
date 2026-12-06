# Copilot instructions

This repository contains Kubernetes training material: topic-based lessons in
`DeepDiveToK8s/`, AKS examples in `AKS/`, manifests in `K8sResources/`, and
security and troubleshooting exercises in `SecureK8s/` and `Troubelshooting/`.
Follow the surrounding lesson's structure and preserve its teaching intent.

## Working in this repository

- Create a feature branch before changing files; do not commit directly to
  `master`. Target `master` when a pull request is requested.
- Keep examples, explanations, commands, and cleanup instructions consistent.
  Explain prerequisites and potential costs for new cloud exercises.
- Examples may demonstrate obsolete APIs, intentional misconfiguration, or
  insecure settings. Do not silently modernize or remove them; explain the
  context and risk when making related changes.
- Never add real credentials, private keys, subscription-specific values, or
  sensitive data. Use placeholders and clearly identify example-only material.
- Do not provision, modify, or destroy cloud or cluster resources without
  explicit authorization. Validation must not require a cluster or Azure login.
- Many `*.sh` files are interactive command collections without shebangs, not
  executable scripts. Preserve that distinction.
- Run the relevant checks documented in `.github/VALIDATION.md`. Do not assume
  all existing examples are valid against current Kubernetes schemas.

## Repository skills

- `branch-workflow`: start file changes on a separate branch.
- `kubernetes-lesson`: create or update a Kubernetes lesson or example.
- `validate-training-changes`: validate changed training material and workflows.
