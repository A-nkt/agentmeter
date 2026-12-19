#!/usr/bin/env python3
"""販売ページ（landing/ と landing/<言語>/）すべてに、言語の切り替えと hreflang を入れ直す。

日本語は landing/index.html、英語は landing/en/、ほかは landing/<言語>/index.html。
<!-- langs --> … <!-- /langs --> と <!-- hreflang --> … <!-- /hreflang --> の間を毎回作り直すので、何度実行してもよい。
使い方: python3 -I tools/landing-langs.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# (コード, フォルダ, 名前)。順は切り替えの並び
LANGS = [('en', 'en', 'English'), ('ja', '', '日本語'), ('zh-Hans', 'zh-Hans', '简体中文'), ('zh-Hant', 'zh-Hant', '繁體中文'),
         ('ko', 'ko', '한국어'), ('de', 'de', 'Deutsch'), ('fr', 'fr', 'Français'), ('es', 'es', 'Español'),
         ('pt-BR', 'pt-BR', 'Português (Brasil)'), ('it', 'it', 'Italiano'), ('nl', 'nl', 'Nederlands'), ('pl', 'pl', 'Polski'),
         ('ru', 'ru', 'Русский'), ('uk', 'uk', 'Українська'), ('tr', 'tr', 'Türkçe'), ('vi', 'vi', 'Tiếng Việt'),
         ('id', 'id', 'Bahasa Indonesia')]


def page(folder):
    return ROOT / folder / 'index.html' if folder else ROOT / 'index.html'


def href(from_folder, to_folder):
    up = '../' if from_folder else ''
    return up + (to_folder + '/' if to_folder else '') if (up or to_folder) else './'


def main():
    present = [(c, f, n) for c, f, n in LANGS if page(f).exists()]
    for code, folder, _ in present:
        p = page(folder)
        s = p.read_text()
        s = re.sub(r'\n?<!-- hreflang -->.*?<!-- /hreflang -->', '', s, flags=re.S)
        s = re.sub(r'<!-- langs -->.*?<!-- /langs -->', '', s, flags=re.S)
        # 以前の手書きの切り替え（英語・日本語の1つのリンク）と hreflang は外す
        s = re.sub(r'\n<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', s)
        s = re.sub(r'<a href="(?:\.\./|en/)" lang="(?:ja|en)">[^<]*</a>', '', s)
        alts = ''.join(f'\n<link rel="alternate" hreflang="{c}" href="{href(folder, f)}">' for c, f, _ in present)
        alts += f'\n<link rel="alternate" hreflang="x-default" href="{href(folder, "en")}">'
        s = s.replace('<link rel="stylesheet"', '<!-- hreflang -->' + alts + '\n<!-- /hreflang -->\n<link rel="stylesheet"', 1)
        items = ''.join(f'<li><a href="{href(folder, f)}" lang="{c}"{" aria-current=\"page\"" if c == code else ""}>{n}</a></li>'
                        for c, f, n in present)
        switch = f'<!-- langs --><details class="langs"><summary aria-label="Language">🌐</summary><ul>{items}</ul></details><!-- /langs -->'
        s = s.replace('</nav></header>', switch + '</nav></header>', 1)
        p.write_text(s)
        print(f'{code}: {p.relative_to(ROOT.parent)}')


if __name__ == '__main__':
    main()
