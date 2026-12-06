import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import validate_changed


class ChangedFilesTests(unittest.TestCase):
    def test_selects_added_modified_and_renamed_files_but_not_deleted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                     "-c", "commit.gpgsign=false", *args],
                    cwd=root,
                    text=True,
                ).strip()

            git("init", "-q")
            for name in ("old name.yaml", "modified.yaml", "deleted.yaml"):
                (root / name).write_text("kind: Pod\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            git("mv", "old name.yaml", "new name.yaml")
            (root / "modified.yaml").write_text("kind: Service\n", encoding="utf-8")
            (root / "deleted.yaml").unlink()
            (root / "added file.yaml").write_text("kind: Pod\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "changes")

            changed = validate_changed.changed_files(root, base, "HEAD")
            self.assertEqual(
                set(changed),
                {Path("new name.yaml"), Path("modified.yaml"), Path("added file.yaml")},
            )

    def test_cli_accepts_valid_yaml_and_rejects_invalid_yaml(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                     "-c", "commit.gpgsign=false", *args],
                    cwd=root, text=True,
                ).strip()

            git("init", "-q")
            git("commit", "--allow-empty", "-qm", "base")
            base = git("rev-parse", "HEAD")
            manifest = root / "example.yaml"
            manifest.write_text("kind: Pod\n", encoding="utf-8")
            git("add", "example.yaml")
            git("commit", "-qm", "valid")
            command = ["python3", str(Path(validate_changed.__file__).resolve()), base, "HEAD"]
            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

            manifest.write_text("kind: [\n", encoding="utf-8")
            git("add", "example.yaml")
            git("commit", "-qm", "invalid")
            result = subprocess.run(command, cwd=root, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Validation failed", result.stderr)


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def write(self, name, contents):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")
        return Path(name)

    def test_multidocument_yaml_and_invalid_yaml(self):
        valid = self.write("valid.yaml", "kind: Pod\n---\nkind: Service\n")
        invalid = self.write("invalid.yaml", "kind: [\n")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertTrue(validate_changed.validate_file(self.root, valid))
            self.assertFalse(validate_changed.validate_file(self.root, invalid))

    @mock.patch("validate_changed.run_check", return_value=True)
    def test_workflows_bicep_and_executable_shell_use_correct_checks(self, run_check):
        workflow = self.write(".github/workflows/test.yml", "name: Test\n")
        bicep = self.write("file with spaces.bicep", "param name string\n")
        script = self.write("script.sh", "#!/bin/sh\necho hello\n")
        snippet = self.write("commands.sh", "kubectl get pods\n")

        for path in (workflow, bicep, script, snippet):
            self.assertTrue(validate_changed.validate_file(self.root, path))

        self.assertEqual(
            [call.args[0] for call in run_check.call_args_list],
            [
                ["ruby", "-rpsych", "-e", "Psych.parse_stream(File.read(ARGV.fetch(0)))", "--", ".github/workflows/test.yml"],
                ["actionlint", ".github/workflows/test.yml"],
                ["bicep", "build", "file with spaces.bicep", "--stdout", "--no-restore"],
                ["shellcheck", "-S", "warning", "script.sh"],
            ],
        )

    @mock.patch("validate_changed.run_check", return_value=False)
    def test_tool_failure_fails_validation(self, _run_check):
        path = self.write("script.sh", "#!/bin/sh\ninvalid\n")
        self.assertFalse(validate_changed.validate_file(self.root, path))

    def test_missing_file_fails_validation(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(validate_changed.validate_file(self.root, Path("missing.yaml")))

    def test_external_command_success_failure_and_missing_tool(self):
        self.assertTrue(validate_changed.run_check([sys.executable, "-c", "pass"], self.root))
        self.assertFalse(validate_changed.run_check([sys.executable, "-c", "exit(2)"], self.root))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(validate_changed.run_check(["missing-validation-tool"], self.root))


if __name__ == "__main__":
    unittest.main()
