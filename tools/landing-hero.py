#!/usr/bin/env python3
"""販売ページの冒頭（見出し・導入ボタン・スマホ通知の見本）と「スマホ通知の設定」の節を入れ直す。

T にある言語だけを書き換える。<!-- hero --> … <!-- /hero --> と <!-- phone --> … <!-- /phone --> の間を
毎回作り直すので、何度実行してもよい。使い方: python3 -I tools/landing-hero.py
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL = 'curl -fsSL https://a-nkt.github.io/agentmeter/install.sh | sh'
# 通知の題と本文は、アプリが実際に出す文言（AgentHooks.alerts、Alerts.evaluate）に合わせる
T = {
    '': {
        'h1': '許可待ちも、上限も。<br>離席中もスマホに届く。',
        'lead': 'Claude Code が許可を待って止まったら、Mac とスマホに知らせます。Claude Code・Codex・Gemini CLI・GitHub Copilot CLI・OpenCode の使用量と回復の時刻は、いつもメニューバーに。読むのはこの Mac のログだけ。ログインもキーチェーンへのアクセスもいりません。',
        'copy': 'コピー', 'copied': 'コピーしました',
        'terms': 'ターミナルに貼って実行します。macOS 13 以降。メーターはずっと無料。スマホ通知などの Pro は14日間試せて、その後は買い切り600円です。',
        'more': ('スマホ通知の設定', 'ほかの入れ方'),
        'now': '今', 'ago': '12分前',
        'notes': [('許可を待っています: ログイン画面の修正', 'Claude needs your permission'),
                  ('Claude Code: 5時間枠の 90% を使いました', 'この5時間枠は 18:10 まで（あと 0:42）。')],
        'caption': 'スマホに届く通知の例（作業名と数値は架空です）',
        'h2': 'スマホ通知の設定',
        'intro': '無料の通知アプリ ntfy を使います。ntfy の登録は不要です。',
        'steps': [('スマホで購読する', 'スマホに <a href="https://ntfy.sh/">ntfy</a> アプリを入れ、「＋」を押します。<strong>いちばん上の欄</strong>に、自分で決めたトピック名を入れて Subscribe を押します。「Use another server」はオフのままにします。'),
                  ('AgentMeter に同じトピックを入れる', 'メニューの「設定…」を開き、「スマホにも送る（ntfy）」に <code>https://ntfy.sh/トピック名</code> を入れて「試しに送る」を押します。スマホに届けば成功です。'),
                  ('許可待ちの通知をオンにする', 'すぐ上の「許可の確認・入力待ちをすぐ知らせる」にチェックを入れます。Claude Code の設定に hook を1つ足します。ほかの hook はそのまま残ります。')],
        'topic': 'トピック名（例: agentmeter-と長いランダムな文字）', 'server': 'Use another server',
        'server_note': 'オフのまま',
        'notes2': ['トピック名を知っている人は、誰でも通知を読めます。推測されにくい長い名前にしてください。',
                   '許可の確認に数秒以内に答えたときは、通知は出ません（Claude Code 2.1.358 での実測は約6秒）。席にいる間は鳴りにくく、離れているときに届きます。',
                   '許可待ちの通知は Claude Code が対象です。送るのは通知の題と本文だけで、ログは送りません。'],
    },
    'en': {
        'h1': 'Waiting for permission? Near a limit?<br>Your phone will tell you.',
        'lead': 'When Claude Code stops to ask for permission, AgentMeter notifies your Mac and your phone. Usage and reset times for Claude Code, Codex, Gemini CLI, GitHub Copilot CLI and OpenCode stay in your menu bar. It reads only the logs on your Mac: no sign-in, no Keychain access.',
        'copy': 'Copy', 'copied': 'Copied',
        'terms': 'Paste it into Terminal. macOS 13 or later. The meter is free forever. Pro, which includes phone notifications, is free for 14 days, then $3.99 one-time.',
        'more': ('Set up phone notifications', 'Other ways to install'),
        'now': 'now', 'ago': '12m ago',
        'notes': [('Needs your permission: Fix login screen', 'Claude needs your permission'),
                  ('Claude Code: 90% of the 5-hour window used', 'This window ends at 18:10 (0:42 left).')],
        'caption': 'Example phone notifications (session name and numbers are made up)',
        'h2': 'Set up phone notifications',
        'intro': 'AgentMeter uses ntfy, a free notification app. You do not need an ntfy account.',
        'steps': [('Subscribe on your phone', 'Install the <a href="https://ntfy.sh/">ntfy</a> app and tap “+”. Type a topic name of your own in <strong>the top field</strong> and tap Subscribe. Leave “Use another server” off.'),
                  ('Enter the same topic in AgentMeter', 'Open Settings… from the menu, enter <code>https://ntfy.sh/your-topic</code> in “Also send to phone (ntfy)” and click “Send a test”. If it shows up on your phone, you are set.'),
                  ('Turn on permission alerts', 'Just above, tick “Notify instantly when Claude Code needs permission or input”. This adds one hook to your Claude Code settings and leaves your other hooks alone.')],
        'topic': 'Topic name (e.g. agentmeter- plus a long random string)', 'server': 'Use another server',
        'server_note': 'leave off',
        'notes2': ['Anyone who knows the topic name can read your notifications, so make it long and hard to guess.',
                   'If you answer a prompt within a few seconds, no notification is sent (about 6 seconds, measured with Claude Code 2.1.358). It stays quiet while you are at your desk and reaches you when you are away.',
                   'Permission alerts are for Claude Code. Only the notification title and text are sent, never your logs.'],
    },
}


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
    for folder, t in T.items():
        p = ROOT / folder / 'index.html' if folder else ROOT / 'index.html'
        s = p.read_text()
        up = '../' if folder else ''
        pushes = ''.join(f'<div class="push"><b>{html.escape(a)}</b><time>{when}</time><span>{html.escape(b)}</span></div>'
                         for (a, b), when in zip(t['notes'], (t['now'], t['ago'])))
        hero = f'''<div class="hero"><div>
<h1>{t['h1']}</h1>
<p class="lead">{t['lead']}</p>
<div class="get"><code>{INSTALL}</code><button type="button" data-copy="{INSTALL}" data-done="{t['copied']}">{t['copy']}</button></div>
<p class="note">{t['terms']}</p>
<p><a href="#phone">{t['more'][0]}</a>　<a href="#install">{t['more'][1]}</a></p>
</div>
<div class="phone"><div class="screen">{pushes}</div><small>{t['caption']}</small></div></div>'''
        s = block(s, 'hero', hero, r'<h1>.*?</h1>\s*<p class="lead">.*?</p>')
        steps = ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in t['steps'])
        notes = ''.join(f'<li>{x}</li>' for x in t['notes2'])
        phone = f'''<section id="phone">
<h2>{t['h2']}</h2>
<p>{t['intro']}</p>
<div class="setup"><ol>{steps}</ol>
<div class="ntfy" aria-hidden="true"><div class="top"><span>Cancel</span><b>Add subscription</b><span>Subscribe</span></div>
<p class="field">{t['topic']}</p><p class="row"><span>{t['server']}</span><em>{t['server_note']}</em><i></i></p></div></div>
<ul class="note">{notes}</ul>
</section>'''
        s = block(s, 'phone', phone, r'(?P<keep>\s*<section id="features">)')
        script = f'<script defer src="{up}site.js"></script>'
        if script not in s:
            s = s.replace('</footer>', '</footer>\n' + script, 1)
        p.write_text(s)
        print(p.relative_to(ROOT))


if __name__ == '__main__':
    main()
