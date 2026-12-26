#!/usr/bin/env python3
"""販売ページの冒頭（見出し・導入ボタン・スマホ通知の見本）と「スマホ通知の設定」の節、
よくある質問の「公式の通知との違い」を入れ直す。

文章は landing-hero.json にある。<!-- hero --> … <!-- /hero --> と <!-- phone --> … <!-- /phone --> の間を
毎回作り直すので、何度実行してもよい。使い方: python3 -I tools/landing-hero.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = 'curl -fsSL https://a-nkt.github.io/agentmeter/install.sh | sh'
# app: アプリが実際に出す通知文と設定の項目名（アプリの訳を変えたらここも直す）。text: ページの文章
T = json.loads(Path(__file__).with_name('landing-hero.json').read_text())


def block(s, name, body, anchor):
    """目印の間を入れ替える。まだ無ければ anchor（正規表現）に当たる部分を置き換える"""
    new = f'<!-- {name} -->\n{body}\n<!-- /{name} -->'
    s, n = re.subn(rf'<!-- {name} -->.*?<!-- /{name} -->', lambda _: new, s, count=1, flags=re.S)
    if n == 0:
        s, n = re.subn(anchor, lambda m: new + (m.group('keep') if 'keep' in m.groupdict() else ''), s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f'{name}: 入れる場所が見つかりません')
    return s


def main():
    for lang, d in T.items():
        a = {k: html.escape(v) for k, v in d['app'].items()}
        t = d['text']
        fill = {k: a[k] for k in ('settings', 'field', 'test', 'check')}
        folder = '' if lang == 'ja' else lang + '/'
        p = ROOT / folder / 'index.html'
        s = p.read_text()
        hero = f'''<div class="hero"><div>
<h1>{t['h1']}</h1>
<p class="lead">{t['lead']}</p>
<div class="get"><code>{INSTALL}</code><button type="button" data-copy="{INSTALL}" data-done="{t['copied']}">{t['copy']}</button></div>
<p class="note">{t['terms']}</p>
<p class="more"><a href="#phone">{t['more1']}</a> <a href="#install">{t['more2']}</a></p>
</div>
<div class="phone"><div class="screen"><div class="push"><b>{a['permission']}</b><time>{t['now']}</time><span>{a['message']}</span></div><div class="push"><b>{a['limit']}</b><time>{t['ago']}</time><span>{a['limitBody']}</span></div></div><small>{t['caption']}</small></div></div>'''
        s = block(s, 'hero', hero, r'<h1>.*?</h1>\s*<p class="lead">.*?</p>')
        steps = ''.join(f"<li><h3>{t['s' + n]}</h3><p>{t['p' + n].format(**fill)}</p></li>" for n in '123')
        notes = ''.join(f"<li>{t['n' + n]}</li>" for n in '123')
        if 'guide' in t:
            notes += f"<li>{t['guide']}</li>"
        phone = f'''<section id="phone">
<h2>{t['h2']}</h2>
<p>{t['intro']}</p>
<div class="setup"><ol>{steps}</ol>
<div class="ntfy" aria-hidden="true"><div class="top"><span>Cancel</span><b>Add subscription</b><span>Subscribe</span></div>
<p class="field">{t['topic']}</p><p class="row"><span>Use another server</span><em>{t['off']}</em><i></i></p></div></div>
<ul class="note">{notes}</ul>
</section>'''
        s = block(s, 'phone', phone, r'(?P<keep>\s*<section id="features">)')
        faq = f"<dt>{t['faq_q']}</dt>\n<dd>{t['faq_a']}</dd>"
        if '<!-- official -->' not in s:
            s = re.sub(r'(<section id="faq">.*?<dl>)', r'\1\n<!-- official --><!-- /official -->', s, count=1, flags=re.S)
        s = block(s, 'official', faq, r'(?!)')
        script = f'<script defer src="{"../" if folder else ""}site.js"></script>'
        if script not in s:
            s = s.replace('</footer>', '</footer>\n' + script, 1)
        p.write_text(s)
        print(p.relative_to(ROOT))


if __name__ == '__main__':
    main()
