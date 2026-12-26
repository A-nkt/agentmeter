#!/usr/bin/env python3
"""販売ページすべてに、言語の切り替えと検索・共有向けの情報（title・canonical・hreflang・OGP）を入れ直し、sitemap.xml を作る。

日本語は landing/index.html、英語は landing/en/、ほかは landing/<言語>/index.html。
<!-- langs --> … <!-- /langs --> と <!-- hreflang --> … <!-- /hreflang --> の間を毎回作り直すので、何度実行してもよい。
使い方: python3 -I tools/landing-langs.py
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# hreflang・canonical・sitemap は絶対 URL で書く決まり
SITE = 'https://a-nkt.github.io/agentmeter/'
# (コード, フォルダ, 名前)。順は切り替えの並び
LANGS = [('en', 'en', 'English'), ('ja', '', '日本語'), ('zh-Hans', 'zh-Hans', '简体中文'), ('zh-Hant', 'zh-Hant', '繁體中文'),
         ('ko', 'ko', '한국어'), ('de', 'de', 'Deutsch'), ('fr', 'fr', 'Français'), ('es', 'es', 'Español'),
         ('pt-BR', 'pt-BR', 'Português (Brasil)'), ('it', 'it', 'Italiano'), ('nl', 'nl', 'Nederlands'), ('pl', 'pl', 'Polski'),
         ('ru', 'ru', 'Русский'), ('uk', 'uk', 'Українська'), ('tr', 'tr', 'Türkçe'), ('vi', 'vi', 'Tiếng Việt'),
         ('id', 'id', 'Bahasa Indonesia')]

# 検索結果に出る題。何のアプリかが分かる語を先に置く
TITLES = {
    'en': 'Claude Code & Codex usage limits in your Mac menu bar',
    'ja': 'Claude Code・Codex の使用量と残りを Mac のメニューバーに',
    'zh-Hans': '在 Mac 菜单栏查看 Claude Code 和 Codex 用量',
    'zh-Hant': '在 Mac 選單列查看 Claude Code 和 Codex 用量',
    'ko': 'Mac 메뉴 막대에서 보는 Claude Code·Codex 사용량',
    'de': 'Claude Code- und Codex-Limits in der Mac-Menüleiste',
    'fr': 'Limites de Claude Code et Codex dans la barre des menus du Mac',
    'es': 'Límites de Claude Code y Codex en la barra de menús del Mac',
    'pt-BR': 'Limites do Claude Code e do Codex na barra de menus do Mac',
    'it': 'Limiti di Claude Code e Codex nella barra dei menu del Mac',
    'nl': 'Limieten van Claude Code en Codex in de menubalk van je Mac',
    'pl': 'Limity Claude Code i Codex na pasku menu Maca',
    'ru': 'Лимиты Claude Code и Codex в строке меню Mac',
    'uk': 'Ліміти Claude Code і Codex у рядку меню Mac',
    'tr': 'Mac menü çubuğunda Claude Code ve Codex limitleri',
    'vi': 'Giới hạn Claude Code và Codex trên thanh menu của Mac',
    'id': 'Batas Claude Code dan Codex di bar menu Mac',
}

# 解説ページ（sitemap に入れる。1言語だけなので hreflang は付けない）
GUIDES = ['en/claude-code-phone-notifications']


def page(folder):
    return ROOT / folder / 'index.html' if folder else ROOT / 'index.html'


def href(from_folder, to_folder):
    up = '../' if from_folder else ''
    return up + (to_folder + '/' if to_folder else '') if (up or to_folder) else './'


def url(folder):
    return SITE + (folder + '/' if folder else '')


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
        alts = ''.join(f'\n<link rel="alternate" hreflang="{c}" href="{url(f)}">' for c, f, _ in present)
        alts += f'\n<link rel="alternate" hreflang="x-default" href="{url("en")}">'
        s = re.sub(r'\n?<!-- seo -->.*?<!-- /seo -->', '', s, flags=re.S)
        title = html.escape(f'{TITLES[code]} — AgentMeter')
        s = re.sub(r'<title>.*?</title>', lambda _: f'<title>{title}</title>', s, count=1, flags=re.S)
        desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
        seo = ''.join(f'\n{t}' for t in (
            f'<link rel="canonical" href="{url(folder)}">',
            '<meta property="og:type" content="website">',
            f'<meta property="og:url" content="{url(folder)}">',
            f'<meta property="og:title" content="{title}">',
            f'<meta property="og:description" content="{desc}">',
            f'<script defer src="{"../" if folder else ""}stats.js"></script>'))
        s = s.replace('<link rel="stylesheet"', '<!-- seo -->' + seo + '\n<!-- /seo -->\n<link rel="stylesheet"', 1)
        s = s.replace('<link rel="stylesheet"', '<!-- hreflang -->' + alts + '\n<!-- /hreflang -->\n<link rel="stylesheet"', 1)
        items = ''.join(f'<li><a href="{href(folder, f)}" lang="{c}"{" aria-current=\"page\"" if c == code else ""}>{n}</a></li>'
                        for c, f, n in present)
        switch = f'<!-- langs --><details class="langs"><summary aria-label="Language">🌐</summary><ul>{items}</ul></details><!-- /langs -->'
        s = s.replace('</nav></header>', switch + '</nav></header>', 1)
        p.write_text(s)
        print(f'{code}: {p.relative_to(ROOT.parent)}')
    locs = ''.join(f'  <url><loc>{url(f)}</loc></url>\n' for f in [f for _, f, _ in present] + GUIDES)
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + locs + '</urlset>\n')


if __name__ == '__main__':
    main()
