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


def fixture(folder, number, audio=b""):
    stem = f"Disc {number}"
    source = bytes([number]) * 2352
    target = b"translated" + source[10:]
    serial = f"TEST-{number}"
    original = hashlib.sha1(source + audio).digest()
    final = hashlib.sha1(target + audio).digest()
    nonce = bytes(24)
    size = len(source) + len(audio)
    if audio:
        header = struct.pack(">8s16sQ20s20s24s", b"TESTDATA", b"V1", size, original, final, nonce)
        prefix = b"/disc\0"
    else:
        header = struct.pack(">8sB16sQ20s20s24s", b"TESTDATA", 1, b"V1", size, original, final, nonce)
        prefix = b"/track1/patch/v1\0"
    master = hashlib.sha256(serial.encode() + prefix + source + audio).digest()
    key = hmac.digest(master, b"stream\0" + nonce, "sha256")
    auth = hmac.digest(master, b"auth\0" + nonce, "sha256")
    delta = zlib.compress(bytes(a ^ b for a, b in zip(source, target)))
    mask = hashlib.blake2b(bytes(8), key=key).digest()
    payload = header + bytes(a ^ b for a, b in zip(delta, mask))
    patch = stem + ".patch"
    (folder / patch).write_bytes(payload + hmac.digest(auth, payload, "sha256"))
    (folder / f"原版 {number}.bin").write_bytes(source)
    return dict(key_serial=serial, magic="TESTDATA", source_sha1=original.hex(),
                target_sha1=final.hex(), size=size, patch=patch, output=stem)


class ReleaseTests(unittest.TestCase):
    def test_readme_disc_table_matches_game_json(self):
        for path in sorted(Path(__file__).parents[1].glob("*/*/game.json")):
            page = (path.parent / "README.md").read_text(encoding="utf-8")
            for disc in json.loads(path.read_text(encoding="utf-8"))["discs"]:
                with self.subTest(game=path.parent.name, disc=disc["output"]):
                    self.assertIn(f"`{disc['source_sha1']}`", page)
                    self.assertIn(f"`{disc['target_sha1']}`", page)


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

    def test_cartridge_may_grow_and_rejects_another_revision(self):
        source, target = bytes(range(256)) * 4, b"translated" + bytes(range(256)) * 9
        nonce, serial = bytes(24), "CART-1"
        master = hashlib.sha256(serial.encode() + b"/disc\0" + source).digest()
        ids = [hashlib.sha1(x).digest() for x in (source, target)]
        head = struct.pack(">8s16sQ20s20s24s", b"TESTDATA", b"V1", len(source), *ids, nonce)
        delta = zlib.compress(bytes(a ^ b for a, b in zip(source.ljust(len(target), b"\0"), target)))
        key = hmac.digest(master, b"stream\0" + nonce, "sha256")
        mask = b"".join(hashlib.blake2b(i.to_bytes(8, "big"), key=key).digest() for i in range(len(delta) // 64 + 1))
        body = head + bytes(a ^ b for a, b in zip(delta, mask))
        (self.root / "cart.patch").write_bytes(
            body + hmac.digest(hmac.digest(master, b"auth\0" + nonce, "sha256"), body, "sha256"))
        rom = self.root / "Game.sfc"
        rom.write_bytes(source)
        self.game = dict(platform="SFC", version="V1", output="Result", discs=[dict(
            format="file-v1", key_serial=serial, magic="TESTDATA", size=len(source), target_size=len(target),
            source_sha1=ids[0].hex(), target_sha1=ids[1].hex(), patch="cart.patch", output="Game ZH")])
        self.player(rom)
        self.assertEqual([p.name for p in self.output.iterdir()], ["Game ZH.sfc"])
        self.assertEqual((self.output / "Game ZH.sfc").read_bytes(), target)
        self.assertEqual(rom.read_bytes(), source)
        for bad in (source[:-1] + b"x", source + bytes(512)):
            rom.write_bytes(bad)
            self.player(rom, "--output", self.root / "Other", success=False)
            self.assertFalse((self.root / "Other").exists())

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

    def test_merged_input_split_output(self):
        self.game["discs"][0]["tracks"] = [
            dict(mode="MODE2/2352", frames=1), dict(mode="AUDIO", frames=2, gap=1)]
        audio = b"a" * 4704
        (self.root / "disc.bin").write_bytes(self.first.read_bytes() + audio)
        cue = self.root / "disc.cue"
        cue.write_text('FILE "disc.bin" BINARY\n TRACK 01 MODE2/2352\n INDEX 01 00:00:00\n'
                       ' TRACK 02 AUDIO\n INDEX 00 00:00:01\n INDEX 01 00:00:02\n')
        self.player(cue)
        self.assertEqual((self.output / "Disc 1 (Track 2).bin").read_bytes(), audio)
        result = (self.output / "Disc 1.cue").read_text()
        self.assertIn('FILE "Disc 1 (Track 2).bin" BINARY', result)
        self.assertIn("INDEX 00 00:00:00\n    INDEX 01 00:00:01", result)

    def test_split_input_merged_output(self):
        audio = b"a" * 4704 + b"b" * 2352
        disc = fixture(self.root, 1, audio)
        disc.update(format="disc-v1", tracks=[
            dict(mode="MODE1/2352", frames=1), dict(mode="AUDIO", frames=2, gap=1),
            dict(mode="AUDIO", frames=1)])
        self.game.update(platform="SS", discs=[disc])
        (self.root / "a.bin").write_bytes(audio[:4704])
        (self.root / "b.bin").write_bytes(audio[4704:])
        cue = self.root / "disc.cue"
        cue.write_text('FILE "原版 1.bin" BINARY\n TRACK 01 MODE1/2352\n INDEX 01 00:00:00\n'
                       'FILE "a.bin" BINARY\n TRACK 02 AUDIO\n INDEX 00 00:00:00\n INDEX 01 00:00:01\n'
                       'FILE "b.bin" BINARY\n TRACK 03 AUDIO\n INDEX 01 00:00:00\n', encoding="utf-8")
        self.player(cue)
        self.assertEqual((self.output / "Disc 1.bin").read_bytes()[2352:], audio)
        self.assertIn("INDEX 01 00:00:03", (self.output / "Disc 1.cue").read_text())
        (self.root / "b.bin").write_bytes(bytes(2352))
        self.assertIn(b"Wrong ", self.player(cue, "--check", success=False))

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
