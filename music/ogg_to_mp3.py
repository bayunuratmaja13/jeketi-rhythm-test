#!/usr/bin/env python3
"""
Convert .ogg files to .mp3 (works on iPhone/iOS).

Requires ffmpeg: https://ffmpeg.org/download.html
  Windows: winget install ffmpeg      Mac: brew install ffmpeg      Linux: sudo apt install ffmpeg

Usage:
  python ogg_to_mp3.py                      # converts every .ogg in the current folder and subfolders
  python ogg_to_mp3.py audio/               # converts every .ogg inside the "audio" folder
  python ogg_to_mp3.py song.ogg             # converts one file
  python ogg_to_mp3.py audio/ -q 2          # higher quality (0 = best, 9 = smallest, default 3)
  python ogg_to_mp3.py audio/ --delete      # delete the .ogg after a successful conversion
  python ogg_to_mp3.py audio/ --songs songs.js   # also change ".ogg" to ".mp3" inside songs.js
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def find_oggs(target: Path):
    if target.is_file():
        return [target] if target.suffix.lower() == ".ogg" else []
    return sorted(p for p in target.rglob("*") if p.suffix.lower() == ".ogg")


def convert(src: Path, quality: int, overwrite: bool) -> bool:
    dst = src.with_suffix(".mp3")
    if dst.exists() and not overwrite:
        print(f"skip (mp3 exists): {dst}")
        return True
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-y" if overwrite else "-n",
        "-i", str(src),
        "-vn",                      # ignore any cover art / video stream
        "-codec:a", "libmp3lame",
        "-q:a", str(quality),       # VBR quality
        "-map_metadata", "0",       # keep title/artist tags
        str(dst),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not dst.exists():
        print(f"FAILED: {src}\n  {result.stderr.strip()}")
        if dst.exists():
            dst.unlink()  # remove half-written file
        return False
    print(f"ok: {src} -> {dst.name}  ({dst.stat().st_size / 1048576:.1f} MB)")
    return True


def update_songs_file(path: Path):
    text = path.read_text(encoding="utf-8")
    count = text.lower().count(".ogg")
    if not count:
        print(f"{path}: no .ogg references found")
        return
    backup = path.with_suffix(path.suffix + ".bak")
    shutil.copyfile(path, backup)
    # replace .ogg / .OGG with .mp3
    import re
    path.write_text(re.sub(r"\.ogg", ".mp3", text, flags=re.IGNORECASE), encoding="utf-8")
    print(f"{path}: replaced {count} reference(s) .ogg -> .mp3 (backup: {backup.name})")


def main():
    ap = argparse.ArgumentParser(description="Convert .ogg to .mp3")
    ap.add_argument("target", nargs="?", default=".", help="file or folder (default: current folder)")
    ap.add_argument("-q", "--quality", type=int, default=3, choices=range(0, 10), metavar="0-9",
                    help="LAME VBR quality, 0 best / 9 smallest (default 3, about 170 kbps)")
    ap.add_argument("--overwrite", action="store_true", help="overwrite existing .mp3 files")
    ap.add_argument("--delete", action="store_true", help="delete the .ogg after a successful conversion")
    ap.add_argument("--songs", metavar="songs.js", help="also rewrite .ogg to .mp3 in this songs.js file")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found. Install it first (see the top of this file).")

    target = Path(args.target)
    if not target.exists():
        sys.exit(f"Not found: {target}")

    files = find_oggs(target)
    if not files:
        sys.exit("No .ogg files found.")
    print(f"Found {len(files)} .ogg file(s)\n")

    ok = failed = 0
    for f in files:
        if convert(f, args.quality, args.overwrite):
            ok += 1
            if args.delete:
                f.unlink()
        else:
            failed += 1

    print(f"\nDone: {ok} converted, {failed} failed")

    # only touch songs.js if everything converted
    if args.songs:
        if failed:
            print("Not updating songs.js because some conversions failed.")
        else:
            update_songs_file(Path(args.songs))


if __name__ == "__main__":
    main()
