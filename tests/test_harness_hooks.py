import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "skills" / "kit-project-bootstrap" / "assets" / "harness"
GUARD = HARNESS / "hooks" / "guard.py"


def run(stage, payload):
    return subprocess.run(
        [sys.executable, str(GUARD), stage],
        input=json.dumps(payload), capture_output=True, text=True,
    )


class GuardHookTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.project = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def edit(self, stage, rel):
        return run(stage, {"cwd": str(self.project), "tool_name": "Edit",
                           "tool_input": {"file_path": str(self.project / rel)}})

    def test_generated_files_are_blocked(self):
        for rel in ("lib/user.g.dart", "lib/user.freezed.dart", "lib/router.gr.dart"):
            result = self.edit("pre", rel)
            self.assertEqual(result.returncode, 2, rel)
            self.assertIn("build_runner", result.stderr)

    def test_secrets_are_blocked_but_examples_allowed(self):
        for rel in (".env", ".env.production", "android/key.properties", "certs/app.pem"):
            self.assertEqual(self.edit("pre", rel).returncode, 2, rel)
        for rel in (".env.example", "lib/main.dart", "lib/app.config.dart"):
            self.assertEqual(self.edit("pre", rel).returncode, 0, rel)

    def test_relative_path_uses_cwd(self):
        result = run("pre", {"cwd": str(self.project), "tool_input": {"file_path": "lib/a.g.dart"}})
        self.assertEqual(result.returncode, 2)

    def test_post_never_blocks_and_is_silent(self):
        source = self.project / "lib" / "main.dart"
        source.parent.mkdir()
        source.write_text("void main(){}\n", encoding="utf-8")
        result = self.edit("post", "lib/main.dart")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.edit("post", "nao/existe.ts").returncode, 0)

    def test_bad_input_does_not_block(self):
        bad = subprocess.run([sys.executable, str(GUARD), "pre"], input="não é json",
                             capture_output=True, text=True)
        self.assertEqual(bad.returncode, 0)
        self.assertEqual(run("pre", {"tool_input": {}}).returncode, 0)

    def test_settings_template_points_to_guard(self):
        settings = json.loads((HARNESS / "settings.json").read_text(encoding="utf-8"))
        commands = [h["command"] for stage in ("PreToolUse", "PostToolUse")
                    for entry in settings["hooks"][stage] for h in entry["hooks"]]
        self.assertTrue(any(c.endswith("guard.py\" pre") for c in commands))
        self.assertTrue(any(c.endswith("guard.py\" post") for c in commands))


if __name__ == "__main__":
    unittest.main()
