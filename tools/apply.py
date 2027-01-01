#!/usr/bin/env python3
"""套用繁體中文補丁。需要 Python 3.8 以上。"""
import argparse
import errno
import hashlib
import hmac
import json
from pathlib import Path
import re
import shutil
import struct
import sys
from typing import NamedTuple
import zlib


HEADER = struct.Struct(">8sB16sQ20s20s24s")
DISC_HEADER = struct.Struct(">8s16sQ20s20s24s")
SECTOR = 2352
TAG = 32
CHUNK = 1024 * 1024
NOT_A_GAME_FILE = (".chd", ".iso", ".img", ".zip", ".7z", ".rar", ".m3u", ".patch")


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Track(NamedTuple):
    path: Path
    offset: int
    size: int
    mode: str
    gap: int

    def blocks(self):
        with self.path.open("rb") as src:
            src.seek(self.offset)
            left = self.size
            while left:
                block = src.read(min(CHUNK, left))
                require(block, f"軌道資料不完整：{self.path}")
                left -= len(block)
                yield block


def frames(value):
    m, s, f = map(int, value.split(":"))
    require(m >= 0 and 0 <= s < 60 and 0 <= f < 75, "光碟時間格式有誤。")
    return (m * 60 + s) * 75 + f


def timecode(n):
    return f"{n // 4500:02d}:{n // 75 % 60:02d}:{n % 75:02d}"


def image(path):
    if path.suffix.lower() == ".bin":
        return [Track(path, 0, path.stat().st_size, "MODE2/2352", 0)]
    if path.suffix.lower() != ".cue":
        require(path.suffix and path.suffix.lower() not in NOT_A_GAME_FILE,
                "請提供 .cue 或 .bin 檔案；卡帶遊戲請提供解壓縮後的遊戲檔。")
        return [Track(path, 0, path.stat().st_size, "FILE", 0)]
    lines = [s.strip() for s in path.read_text(encoding="utf-8-sig").splitlines()
             if s.strip() and not s.lstrip().upper().startswith(("REM ", "CATALOG "))]
    error = f"不支援這份光碟配置，請確認 .cue 和所有 .bin：{path}"
    tracks = []
    current = None
    while lines:
        match = re.fullmatch(r'FILE\s+(?:"([^"]+)"|(\S+))\s+BINARY', lines[0], re.I)
        if match:
            lines.pop(0)
            current = path.parent / (match[1] or match[2]).replace("\\", "/")
        require(current and lines, error)
        spec = lines.pop(0).upper().split()
        modes = ("AUDIO",) if tracks else ("MODE1/2352", "MODE2/2352")
        require(len(spec) == 3 and spec[:2] == ["TRACK", f"{len(tracks)+1:02d}"]
                and spec[2] in modes, error)
        indexes = []
        while lines and lines[0].upper().startswith("INDEX"):
            _, number, stamp = lines.pop(0).split()
            indexes.append((number, frames(stamp)))
        require([i for i, _ in indexes] in (["01"], ["00", "01"]), error)
        start = indexes[0][1] * SECTOR
        gap = indexes[-1][1] - indexes[0][1]
        require(gap >= 0 and (tracks or not gap), error)
        if match:
            require(start == 0 and all(t.path != current for t in tracks), error)
        else:
            last = tracks[-1]
            require(last.offset < start, error)
            tracks[-1] = last._replace(size=start-last.offset)
        size = current.stat().st_size - start
        require(size > gap * SECTOR and size % SECTOR == 0, error)
        tracks.append(Track(current, start, size, spec[2], gap))
    require(tracks, error)
    return tracks


def digest(tracks, extra=()):
    sha = hashlib.sha1()
    for track in tracks:
        for block in track.blocks():
            sha.update(block)
            for key in extra:
                key.update(block)
    return sha.hexdigest()


def single_file(disc):
    return disc.get("format") == "file-v1"


def matches(disc, tracks):
    if single_file(disc):
        return [(t.mode, t.size) for t in tracks] == [("FILE", disc["size"])]
    layout = disc.get("tracks")
    if not layout:
        return len(tracks) == 1 and tracks[0].mode == "MODE2/2352"
    return len(layout) == len(tracks) and all(
        (t.mode, t.size, t.gap) == (d["mode"], d["frames"] * SECTOR, d.get("gap", 0))
        for d, t in zip(layout, tracks))


def whole_disc(disc):
    return disc.get("format") in ("disc-v1", "file-v1")


def cue_track(index, track, start):
    result = f"  TRACK {index:02d} {track.mode}\n"
    if track.gap:
        result += f"    INDEX 00 {timecode(start)}\n"
    return result + f"    INDEX 01 {timecode(start + track.gap)}\n"


def identify(discs, paths, check_only):
    require(len(paths) == len(discs), f"請提供全部 {len(discs)} 份遊戲載體，順序不限。")
    remaining = {d["source_sha1"]: d for d in discs}
    found = {}
    for path in paths:
        tracks = image(path)
        print(f"驗證原版遊戲載體：{path}", flush=True)
        candidates = {s: d for s, d in remaining.items() if matches(d, tracks)}
        require(candidates, "遊戲檔案不符。多軌光碟請選 .cue，並備齊所有 .bin；卡帶請用未修改的原版。")
        merged = whole_disc(next(iter(candidates.values())))
        source = tracks if merged else tracks[:1]
        size = sum(t.size for t in source)
        suffix = b"/disc\0" if merged else b"/track1/patch/v1\0"
        keys = {sha: hashlib.sha256(d["key_serial"].encode("ascii") + suffix)
                for sha, d in candidates.items() if not check_only and d["size"] == size}
        actual = digest(source, keys.values())
        require(actual in candidates and candidates[actual]["size"] == size,
                f"遊戲載體版本不符或重複 (Wrong version)：{path}\n"
                f"預期 SHA-1：{', '.join(remaining)}\n實際 SHA-1：{actual}")
        del remaining[actual]
        found[actual] = (tracks, None if check_only else keys[actual].digest())
    return found


def xor(a, b):
    require(len(a) == len(b), "原版遊戲載體資料不完整。")
    return (int.from_bytes(a, "little") ^ int.from_bytes(b, "little")).to_bytes(len(a), "little")


def patched(path, master, disc, version, tracks):
    data = path.read_bytes()
    header = DISC_HEADER if whole_disc(disc) else HEADER
    require(len(data) > header.size + TAG, f"補丁不完整：{path}")
    if whole_disc(disc):
        magic, release, size, original, target, nonce = header.unpack_from(data)
        fmt = 1
    else:
        magic, fmt, release, size, original, target, nonce = header.unpack_from(data)
    auth = hmac.digest(master, b"auth\0" + nonce, "sha256")
    tag = hmac.digest(auth, data[:-TAG], "sha256")
    require(hmac.compare_digest(tag, data[-TAG:]), f"補丁驗證失敗，請重新下載：{path}")
    require((magic, fmt, release.rstrip(b"\0"), size, original.hex(), target.hex()) ==
            (disc["magic"].encode("ascii"), 1, version.encode("ascii"), disc["size"],
             disc["source_sha1"], disc["target_sha1"]), f"補丁版本不符：{path}")

    key = hmac.digest(master, b"stream\0" + nonce, "sha256")
    stream = zlib.decompressobj()
    payload = memoryview(data)[header.size:-TAG]
    size = disc["target_size"] if single_file(disc) else tracks[0].size
    with tracks[0].path.open("rb") as src:
        for pos in range(0, len(payload), 8192):
            block = payload[pos:pos + 8192]
            mask = b"".join(hashlib.blake2b(i.to_bytes(8, "big"), key=key).digest()
                            for i in range(pos // 64, (pos + len(block) + 63) // 64))
            delta = stream.decompress(xor(block, mask[:len(block)]))
            size -= len(delta)
            require(size >= 0 and not stream.unused_data, "補丁資料錯誤。")
            old = src.read(len(delta))
            yield xor(old.ljust(len(delta), b"\0") if single_file(disc) else old, delta)
    require(stream.eof and size == 0, "補丁資料不完整。")
    if whole_disc(disc):
        for track in tracks[1:]:
            yield from track.blocks()


def filename(name):
    require(name not in ("", ".", "..") and not re.search(r'[\\/:*?"<>|\x00-\x1f]', name),
            f"輸出檔名無效：{name}")
    return name


def apply(args):
    game = json.loads((args.game / "game.json").read_text(encoding="utf-8"))
    discs = game["discs"]
    require(discs and (game["platform"] in ("PS1", "SS") or all(map(single_file, discs))), "不支援此遊戲。")
    found = identify(discs, args.images, args.check)
    if args.check:
        print("原版遊戲載體驗證成功。 (Verified)")
        return

    name = filename(game["output"])
    out = args.output or args.images[0].parent / name
    needed = 65536 + sum(d["target_size"] if single_file(d) else sum(t.size for t in found[d["source_sha1"]][0])
                         for d in discs)
    require(shutil.disk_usage(out.parent).free >= needed, f"磁碟空間不足，需要 {needed:,} 位元組。")
    created = []

    def write(path, blocks):
        with path.open("xb") as dst:
            created.append(path)
            for block in blocks:
                dst.write(block)

    playlist = []
    out.mkdir()
    try:
        for disc in discs:
            stem = filename(disc["output"])
            print(f"套用補丁：{stem}", flush=True)
            tracks, master = found[disc["source_sha1"]]
            split = len(tracks) > 1 and not whole_disc(disc)
            suffix = tracks[0].path.suffix if single_file(disc) else ".bin"
            binary = out / (stem + (" (Track 1)" if split else "") + suffix)
            write(binary, patched(args.game / disc["patch"], master, disc, game["version"], tracks))
            actual = digest(image(binary))
            require(actual == disc["target_sha1"], f"輸出驗證失敗：{binary}，SHA-1：{actual}")
            print(f"驗證成功 SHA-1：{actual}")
            if single_file(disc):
                launch = binary
                playlist.append(launch.name + "\n")
                continue
            cue = f'FILE "{binary.name}" BINARY\n'
            start = 0
            for index, track in enumerate(tracks, 1):
                if split and index > 1:
                    audio = out / f"{stem} (Track {index}).bin"
                    write(audio, track.blocks())
                    require(digest(image(audio)) == digest([track]), f"音軌複製失敗：{audio}")
                    cue += f'FILE "{audio.name}" BINARY\n'
                    start = 0
                cue += cue_track(index, track, start)
                start += track.size // SECTOR
            launch = out / (stem + ".cue")
            write(launch, [cue.encode("utf-8")])
            playlist.append(launch.name + "\n")
        if len(discs) > 1:
            launch = out / (name + ".m3u")
            write(launch, ["".join(playlist).encode("utf-8")])
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        out.rmdir()
        raise
    print(f"完成！請用模擬器開啟 (Open)：{launch}")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path, help="含 game.json 的遊戲資料夾")
    parser.add_argument("images", type=Path, nargs="+", help="原版 .cue、.bin 或卡帶檔，順序不限")
    parser.add_argument("--output", type=Path, help="新資料夾，預設在第一個輸入檔旁")
    parser.add_argument("--check", action="store_true", help="只驗證原版遊戲載體")
    try:
        apply(parser.parse_args())
    except FileExistsError as exc:
        parser.error(f"輸出已存在，請指定新資料夾：{exc.filename}")
    except FileNotFoundError as exc:
        parser.error(f"找不到檔案或資料夾：{exc.filename}")
    except OSError as exc:
        parser.error("磁碟空間不足。" if exc.errno == errno.ENOSPC else f"讀寫失敗：{exc}")
    except (ValueError, KeyError, TypeError, zlib.error) as exc:
        parser.error(f"無法完成：{exc}")
    except KeyboardInterrupt:
        parser.exit(1, "已取消。\n")


if __name__ == "__main__":
    main()
