import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from patch import pasted_path
from test_apply import fixture


ROOT = Path(__file__).resolve().parents[1]


class InterfaceTests(unittest.TestCase):
    def test_paste(self):
        windows = r"C:\中文 遊戲 (1) & !\Disc.bin"
        unix = "/中文 遊戲 (1) & !/Disc.bin"
        for pasted, expected in [
            (windows, windows),
            (f'"{windows}" ', windows),
            (f"& '{windows}' ", windows),
            (r"& 'C:\It''s.bin' ", r"C:\It's.bin"),
            (f"'{unix}' ", unix),
            (r"/中文\ 遊戲\ \(1\)\ \&\ \!/Disc.bin ", unix),
        ]:
            with self.subTest(pasted=pasted):
                self.assertEqual(pasted_path(pasted), Path(expected))

    def make_game(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT / "tools")
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        self.root = self.cwd / "中文 補丁 (1) & !"
        tools = self.root / "tools"
        tools.mkdir(parents=True)
        for script in ("apply.py", "patch.py"):
            shutil.copy(ROOT / "tools" / script, tools)
        game = self.root / "ps1" / "example"
        game.mkdir(parents=True)
        metadata = dict(title={"zh": "測試遊戲"}, version="V1", platform="PS1",
                        output="Result", discs=[fixture(game, 1)])
        (game / "game.json").write_text(json.dumps(metadata), encoding="utf-8")
        self.disc = game / "原版 1.bin"

    def play(self, command, answers=""):
        result = subprocess.run(command, cwd=self.cwd, input=answers.encode("utf-8"),
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30,
                                env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        output = result.stdout.decode("utf-8", errors="replace")
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("測試遊戲", output)
        self.assertIn("Disc 1.cue", output)
        binary = self.disc.parent / "Result" / "Disc 1.bin"
        self.assertEqual(binary.read_bytes(), b"translated" + b"\x01" * 2342)
        return output

    def test_retry(self):
        self.make_game()
        wrong = self.cwd / "錯誤 光碟.bin"
        wrong.write_bytes(bytes(2352))
        output = self.play([sys.executable, "-B", self.root / "tools" / "patch.py"],
                           f'1\n"{wrong}" \n1\n& \'{self.disc}\' \n')
        self.assertIn("光碟版本不符", output)

    def test_native_launcher(self):
        self.make_game()
        script = {"win32": "patch-windows.bat", "darwin": "patch-mac.command"}.get(
            sys.platform, "patch-linux.sh")
        launcher = shutil.copy(ROOT / script, self.root)
        if sys.platform == "win32":
            self.play(f'cmd.exe /d /v:off /s /c ""{launcher}" "{self.disc}""', "\n")
        else:
            self.play([launcher, self.disc])

    @unittest.skipUnless(sys.platform == "darwin", "Also exercise Linux script on macOS")
    def test_linux_under_bash(self):
        self.make_game()
        launcher = shutil.copy(ROOT / "patch-linux.sh", self.root)
        self.play(["bash", launcher], f'1\n"{self.disc}"\n')


if __name__ == "__main__":
    unittest.main()
