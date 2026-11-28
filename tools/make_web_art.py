"""make_web_art.py - Web copies of the lab openers for the lab sheets.

The full-size art (art/<id>.png, about 3 MB each) is for slides. Each lab
sheet's Start tab shows its walkthrough deck's opener, loaded over the web,
so this writes a small WebP copy (transparency kept, 800 px wide) of every
lab opener to art/web/<id>.webp.

Usage:
    python3 tools/make_web_art.py                  # every lab opener
    python3 tools/make_web_art.py m1_l2_opener     # just these
"""
import sys
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / 'art' / 'web'
WIDTH = 800


def main(only):
    OUT.mkdir(parents=True, exist_ok=True)
    for png in sorted((REPO / 'art').glob('m[0-9]_l[0-9]_opener.png')):
        if only and png.stem not in only:
            continue
        im = Image.open(png).convert('RGBA')
        if im.width > WIDTH:
            im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
        dest = OUT / f'{png.stem}.webp'
        im.save(dest, 'WEBP', quality=82, method=4)
        print(f'{dest.name}: {dest.stat().st_size // 1024} KB')


if __name__ == '__main__':
    main(set(sys.argv[1:]))
