# -*- coding: utf-8 -*-
"""Post-process published playlists:
1. Strip emoji/special chars from group titles (TiviMate can't render them).
2. Drop the x-tvg-url attribute from the #EXTM3U header when it points at a .gz
   file: some TV players abort playlist parsing when the EPG can't be decoded
   inline, leaving the channel list empty.
"""
import glob
import os
import re

DIRS = ["pages-site", "release-assets"]
GZ_EPG = re.compile(r'#EXTM3U\s+x-tvg-url="[^"]*\.gz"')


def clean(s):
    out = ''.join(
        ch for ch in s
        if ('\u4e00' <= ch <= '\u9fff')
        or (ch.isascii() and ch.isalnum())
        or ch in ' -_+'
    )
    return out.strip() or '其他'


def main():
    changed = 0
    seen = 0
    for d in DIRS:
        for path in glob.glob(os.path.join(d, '*')):
            if not path.endswith(('.m3u', '.m3u8', '.txt')):
                continue
            seen += 1
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.read().splitlines()

            new = []
            for idx, ln in enumerate(lines):
                if idx == 0 and ln.startswith('#EXTM3U'):
                    ln = GZ_EPG.sub('#EXTM3U', ln)
                if 'group-title="' in ln:
                    ln = re.sub(
                        r'group-title="([^"]*)"',
                        lambda m: 'group-title="%s"' % clean(m.group(1)),
                        ln,
                    )
                elif ln.rstrip().endswith(',#genre#'):
                    name = ln.rstrip()[: -len(',#genre#')]
                    ln = clean(name) + ',#genre#'
                new.append(ln)

            text = '\n'.join(new) + '\n'
            orig = '\n'.join(lines) + '\n'
            if text != orig:
                with open(path, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(text)
                changed += 1
                print('cleaned:', path)

    print('files seen: %d, cleaned: %d' % (seen, changed))


if __name__ == '__main__':
    main()
