import hashlib
import hmac
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib


def fixture(folder, number):
    stem = f"Disc {number}"
    source = bytes([number]) * 2352
    target = b"translated" + source[10:]
    serial = f"TEST-{number}"
    original = hashlib.sha1(source).digest()
    final = hashlib.sha1(target).digest()
    nonce = bytes(24)
    header = struct.pack(">8sB16sQ20s20s24s", b"TESTDATA", 1, b"V1", len(source),
                         original, final, nonce)
    master = hashlib.sha256(serial.encode() + b"/track1/patch/v1\0" + source).digest()
    key = hmac.digest(master, b"stream\0" + nonce, "sha256")
    auth = hmac.digest(master, b"auth\0" + nonce, "sha256")
    delta = zlib.compress(bytes(a ^ b for a, b in zip(source, target)))
    mask = hashlib.blake2b(bytes(8), key=key).digest()
    payload = header + bytes(a ^ b for a, b in zip(delta, mask))
    patch = stem + ".patch"
    (folder / patch).write_bytes(payload + hmac.digest(auth, payload, "sha256"))
    (folder / f"原版 {number}.bin").write_bytes(source)
    return dict(key_serial=serial, magic="TESTDATA", source_sha1=original.hex(),
                target_sha1=final.hex(), size=len(source), patch=patch, output=stem)


class PlayerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.output = self.root / "Result"
        self.first = self.root / "原版 1.bin"
        self.game = dict(platform="PS1", version="V1", output="Result",
                         discs=[fixture(self.root, 1)])

    def player(self, *args, success=True):
        (self.root / "game.json").write_text(json.dumps(self.game), encoding="utf-8")
        result = subprocess.run([sys.executable, "-B", Path(__file__).with_name("apply.py"),
                                 self.root, *args], capture_output=True,
                                env=dict(os.environ, PYTHONIOENCODING="cp950"))
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        self.assertEqual(self.first.read_bytes(), b"\x01" * 2352)
        return result.stderr

    def test_cue(self):
        cue = self.root / "中文 🎮.cue"
        cue.write_text('FILE "原版 1.bin" BINARY\n TRACK 01 MODE2/2352\n INDEX 01 00:00:00\n',
                       encoding="utf-8-sig")
        self.player(cue)
        self.assertEqual((self.output / "Disc 1.bin").read_bytes(), b"translated" + b"\x01" * 2342)
        self.assertIn('"Disc 1.bin"', (self.output / "Disc 1.cue").read_text())

    def test_wrong_disc(self):
        wrong = self.root / "🎮.bin"
        wrong.write_bytes(bytes(2352))
        error = self.player(wrong, success=False)
        for path in (wrong, self.first):
            self.assertIn(hashlib.sha1(path.read_bytes()).hexdigest().encode(), error)
        self.assertFalse(self.output.exists())

    def test_check_without_patch(self):
        (self.root / "Disc 1.patch").unlink()
        self.player(self.first, "--check")
        self.assertFalse(self.output.exists())

    def test_corrupt_second_patch(self):
        self.game["discs"].append(fixture(self.root, 2))
        patch = self.root / "Disc 2.patch"
        patch.write_bytes(patch.read_bytes() + b"x")
        self.player(self.first, self.root / "原版 2.bin", success=False)
        self.assertFalse(self.output.exists())

    def test_swapped_order(self):
        self.game["discs"].append(fixture(self.root, 2))
        out = self.root / "新 資料夾"
        self.player(self.root / "原版 2.bin", self.first, "--output", out)
        self.assertEqual((out / "Result.m3u").read_text(), "Disc 1.cue\nDisc 2.cue\n")

    def test_existing_output(self):
        self.output.mkdir()
        existing = self.output / "Disc 1.bin"
        existing.write_bytes(b"keep")
        self.player(self.first, success=False)
        self.assertEqual(existing.read_bytes(), b"keep")
        self.assertEqual(list(self.output.iterdir()), [existing])


if __name__ == "__main__":
    unittest.main()
