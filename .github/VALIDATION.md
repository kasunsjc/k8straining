# Validating changes

The pull-request workflow compares the PR head with its base merge point and
checks added, modified, and renamed files. Deleted files are not checked. It
requires no cluster, Azure login, or repository write permissions.

- YAML (`.yaml` and `.yml`) is parsed as multi-document YAML using Ruby's Psych
  parser. This checks syntax, not Kubernetes API compatibility, and also covers
  non-Kubernetes YAML.
- GitHub Actions workflow YAML is additionally checked with actionlint.
- Bicep is compiled with `bicep build --stdout --no-restore`; nothing is deployed
  or fetched from an external module registry.
- ShellCheck checks `.sh` files beginning with a shebang. Other `.sh` files are
  training command collections and are not executed or linted as scripts.

To run the same checks locally, install Git, Python 3, Ruby with Psych, Bicep
0.34.44, actionlint 1.7.7, and ShellCheck, and make them available on `PATH`.
Then run:

```sh
python3 -m unittest discover -s .github/scripts -p 'test_*.py'
python3 .github/scripts/validate_changed.py origin/master HEAD
```

The comparison requires the base commit and merge base to be available locally.
The relevant external tool is needed only when a file of its type is changed.
Tool installation can require network access; validation does not use a cluster
or Azure credentials. Bicep files that depend on external modules require those
modules to be present in the local Bicep cache before validation.

An intentionally invalid YAML example will fail syntax validation if changed.
Prefer a valid example that demonstrates the same concept. If invalid syntax is
essential to the lesson, document the reason in the lesson and propose a
reviewable exception for that exact file and check in the validation script.
Never broadly skip a directory or exempt GitHub Actions workflow configuration.
