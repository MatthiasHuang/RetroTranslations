"""繁體中文補丁互動介面。"""
import errno
import json
from pathlib import Path
import re
import shlex
import sys
from types import SimpleNamespace
import zlib

import apply


ROOT = Path(__file__).resolve().parents[1]


def pasted_path(text):
    text = text.strip()
    if text.startswith("& "):
        text = text[2:].lstrip()
    if text.startswith("'") and text.endswith("'") and "'\\''" not in text:
        text = text[1:-1].replace("''", "'")
    elif text.startswith('"') and text.endswith('"'):
        text = text[1:-1]
    elif not re.match(r"^[A-Za-z]:[\\/]|^\\\\", text) and "\\" in text:
        words = shlex.split(text)
        if len(words) == 1:
            text = words[0]
    return Path(text).expanduser()


def select(games, images):
    if images:
        print("正在辨識遊戲載體，請稍候……", flush=True)
        tracks = apply.image(images[0])
        hashes = {}
        for folder, game in games:
            for disc in game["discs"]:
                if apply.matches(disc, tracks):
                    count = len(tracks) if apply.whole_disc(disc) else 1
                    if count not in hashes:
                        hashes[count] = apply.digest(tracks[:count])
                    if hashes[count] == disc["source_sha1"]:
                        return folder, game
        if hashes:
            raise ValueError(f"找不到相符的原版遊戲載體，請確認版本。實際 SHA-1：{', '.join(hashes.values())}")
        raise ValueError("遊戲檔案不符。多軌光碟請選 .cue，並備齊所有 .bin；卡帶請用未修改的原版。")

    for i, (_, game) in enumerate(games, 1):
        print(f'{i}. {game["title"]["zh"]}（{game["platform"]}，{game["version"]}）')
    while True:
        choice = input("請輸入遊戲編號，按 Enter 確認（直接按 Enter 離開）：").strip()
        if not choice:
            raise EOFError
        if choice.isdecimal() and 1 <= int(choice) <= len(games):
            return games[int(choice) - 1]
        print("請輸入清單中的數字。")


def run():
    games = []
    for path in sorted(ROOT.glob("*/*/game.json")):
        games.append((path.parent, json.loads(path.read_text(encoding="utf-8"))))
    if not games:
        print("找不到遊戲資料，請先完整解壓縮 ZIP。")
        return 1
    images = [Path(arg) for arg in sys.argv[1:]]
    while True:
        try:
            folder, game = select(games, images)
            count = len(game["discs"])
            print(f'{game["title"]["zh"]} {game["version"]}，共 {count} 張，順序不限。')
            while len(images) < count:
                kind = "原版遊戲" if apply.single_file(game["discs"][0]) else ".cue" if game["discs"][0].get("tracks") else ".cue 或 .bin"
                answer = input(f"請拖入第 {len(images) + 1} 個 {kind} 檔，再按 Enter：")
                if not answer.strip():
                    raise EOFError
                images.append(pasted_path(answer))
            apply.apply(SimpleNamespace(game=folder, images=images, output=None, check=False))
            return 0
        except FileExistsError as exc:
            print(f"輸出資料夾已存在，請先移走或重新命名：{exc.filename}")
        except FileNotFoundError as exc:
            print(f"找不到檔案，請確認路徑並完整解壓縮：{exc.filename}")
        except OSError as exc:
            print("磁碟空間不足。" if exc.errno == errno.ENOSPC else f"無法讀寫檔案：{exc}")
        except (ValueError, zlib.error) as exc:
            print(f"無法完成：{exc}")
        print("請重新選擇遊戲和遊戲載體。")
        images = []


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")
    try:
        sys.exit(run())
    except (EOFError, KeyboardInterrupt):
        print("\n已取消。")
        sys.exit(1)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"無法讀取遊戲資料，請重新解壓縮：{exc}")
        sys.exit(1)
