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
import zlib


HEADER = struct.Struct(">8sB16sQ20s20s24s")
TAG = 32
CHUNK = 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def image(path):
    if path.suffix.lower() == ".bin":
        return path
    require(path.suffix.lower() == ".cue", "請提供 .cue 或 .bin 檔案。")
    lines = [s.strip() for s in path.read_text(encoding="utf-8-sig").splitlines()
             if s.strip() and not s.lstrip().upper().startswith("REM ")]
    match = re.fullmatch(r'FILE\s+(?:"([^"]+)"|(\S+))\s+BINARY', lines[0], re.I) if lines else None
    require(match and [s.upper().split() for s in lines[1:]] == [
        ["TRACK", "01", "MODE2/2352"], ["INDEX", "01", "00:00:00"]],
        f"僅支援從零開始的單軌 MODE2/2352 光碟：{path}")
    return path.parent / (match[1] or match[2]).replace("\\", "/")


def digest(path, extra=()):
    sha = hashlib.sha1()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(CHUNK), b""):
            sha.update(block)
            for key in extra:
                key.update(block)
    return sha.hexdigest()


def identify(discs, paths, check_only):
    require(len(paths) == len(discs), f"請提供全部 {len(discs)} 張光碟，順序不限。")
    remaining = {d["source_sha1"]: d for d in discs}
    found = {}
    for path in paths:
        source = image(path)
        print(f"驗證原版光碟：{source}", flush=True)
        size = source.stat().st_size
        # Size narrows the keys to derive in this pass. Only SHA-1 identifies a disc.
        keys = {sha: hashlib.sha256(d["key_serial"].encode("ascii") + b"/track1/patch/v1\0")
                for sha, d in remaining.items() if not check_only and d["size"] == size}
        actual = digest(source, keys.values())
        require(actual in remaining and remaining[actual]["size"] == size,
                f"光碟版本不符或重複 (Wrong disc)：{source}\n"
                f"預期 SHA-1：{', '.join(remaining)}\n實際 SHA-1：{actual}")
        del remaining[actual]
        found[actual] = (source, None if check_only else keys[actual].digest())
    return found


def xor(a, b):
    require(len(a) == len(b), "原版光碟資料不完整。")
    return (int.from_bytes(a, "little") ^ int.from_bytes(b, "little")).to_bytes(len(a), "little")


def patched(path, master, disc, version, source):
    data = path.read_bytes()
    require(len(data) > HEADER.size + TAG, f"補丁不完整：{path}")
    magic, fmt, release, size, original, target, nonce = HEADER.unpack_from(data)
    auth = hmac.digest(master, b"auth\0" + nonce, "sha256")
    tag = hmac.digest(auth, data[:-TAG], "sha256")
    require(hmac.compare_digest(tag, data[-TAG:]), f"補丁驗證失敗，請重新下載：{path}")
    require((magic, fmt, release.rstrip(b"\0"), size, original.hex(), target.hex()) ==
            (disc["magic"].encode("ascii"), 1, version.encode("ascii"), disc["size"],
             disc["source_sha1"], disc["target_sha1"]), f"補丁版本不符：{path}")

    key = hmac.digest(master, b"stream\0" + nonce, "sha256")
    stream = zlib.decompressobj()
    payload = memoryview(data)[HEADER.size:-TAG]
    with source.open("rb") as src:
        for pos in range(0, len(payload), 8192):
            block = payload[pos:pos + 8192]
            mask = b"".join(hashlib.blake2b(i.to_bytes(8, "big"), key=key).digest()
                            for i in range(pos // 64, (pos + len(block) + 63) // 64))
            delta = stream.decompress(xor(block, mask[:len(block)]))
            size -= len(delta)
            require(size >= 0 and not stream.unused_data, "補丁資料錯誤。")
            yield xor(src.read(len(delta)), delta)
    require(stream.eof and size == 0, "補丁資料不完整。")


def filename(name):
    require(name not in ("", ".", "..") and not re.search(r'[\\/:*?"<>|\x00-\x1f]', name),
            f"輸出檔名無效：{name}")
    return name


def apply(args):
    game = json.loads((args.game / "game.json").read_text(encoding="utf-8"))
    discs = game["discs"]
    require(game["platform"] == "PS1" and discs and not any("tracks" in d for d in discs),
            "目前僅支援 PS1 單軌光碟。")
    found = identify(discs, args.images, args.check)
    if args.check:
        print("原版光碟驗證成功。 (Verified)")
        return

    name = filename(game["output"])
    out = args.output or args.images[0].parent / name
    needed = sum(d["size"] for d in discs) + 65536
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
            source, master = found[disc["source_sha1"]]
            binary = out / (stem + ".bin")
            write(binary, patched(args.game / disc["patch"], master, disc, game["version"], source))
            actual = digest(binary)
            require(actual == disc["target_sha1"], f"輸出驗證失敗：{binary}，SHA-1：{actual}")
            print(f"驗證成功 SHA-1：{actual}")
            cue = f'FILE "{binary.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'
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
    parser.add_argument("images", type=Path, nargs="+", help="原版 .cue 或 .bin，順序不限")
    parser.add_argument("--output", type=Path, help="新資料夾，預設在第一個輸入檔旁")
    parser.add_argument("--check", action="store_true", help="只驗證原版光碟")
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
