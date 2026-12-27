# AgentMeter

**Claude Code and Codex limits in your Mac menu bar, with alerts on your Mac and phone.**

![AgentMeter menu bar badges and mini window](img/display.png)

AgentMeter shows how much you have used and when it resets for Claude Code, Codex, Gemini CLI, GitHub Copilot CLI and OpenCode. It reads the logs already on your Mac: no sign-in, no API key, no Keychain access.

```sh
curl -fsSL https://a-nkt.github.io/agentmeter/install.sh | sh
```

Or with Homebrew:

```sh
brew tap A-nkt/tap
brew trust A-nkt/tap
brew install --cask agentmeter
```

macOS 13 or later. [Website](https://a-nkt.github.io/agentmeter/en/) (17 languages) · [Releases](https://github.com/A-nkt/agentmeter/releases) · [日本語](https://a-nkt.github.io/agentmeter/)

## Free

- Usage and reset times for all five tools, several accounts side by side
- Alerts when you get close to a limit and when it resets
- Five menu bar styles and an always-on-top mini window
- `agentmeter --line` and `--json` for tmux, SketchyBar or scripts
- An MCP server, so agents can check their own limits: `claude mcp add agentmeter -- /Applications/AgentMeter.app/Contents/MacOS/AgentMeter --mcp`
- `agentmeter --guard 90` exits non-zero near a limit, for scripts and hooks

## Pro ($3.99 one-time, 14-day trial)

- What used your 5-hour window, by session and folder, and when you will hit the limit at this pace
- 7, 30 and 90-day reports with CSV and JSON export
- An alert when Claude Code needs your permission or input
- Alerts on your phone through ntfy, Slack or Discord

![Details window with sample data](img/detail-benchmark-en.png)

## Good to know

- **Privacy:** it goes online only if you turn on phone notifications, and then sends only the notification title and text. [Privacy policy](https://a-nkt.github.io/agentmeter/privacy.html#en)
- **Not notarized by Apple.** The installer checks the SHA-256 of the download. If you download the zip with a browser, macOS asks you to allow the app under System Settings › Privacy & Security.
- **Closed source.** This repository holds the website, the install scripts and the releases. If you want an open-source meter, try [CodexBar](https://github.com/steipete/CodexBar) or [ccusage](https://github.com/ccusage/ccusage).
- **Uninstall:** `curl -fsSL https://a-nkt.github.io/agentmeter/uninstall.sh | sh` restores your Claude Code status line and hooks.

Questions and bug reports are welcome in [Issues](https://github.com/A-nkt/agentmeter/issues).

## Guides

- [What used up your Claude Code limit? 4 ways to find out](https://a-nkt.github.io/agentmeter/en/claude-code-usage-limit-breakdown/)
- [Get Claude Code permission prompts on your phone: 3 ways compared](https://a-nkt.github.io/agentmeter/en/claude-code-phone-notifications/)

<details><summary>Maintaining the site</summary>

- `tools/landing-langs.py` rebuilds the language switcher and `hreflang` links on every page.
- `tools/landing-buy.py <payment-link-url>` rebuilds the buy button and checkout notes on every page.
- `tools/landing-hero.py` rebuilds the top section from `tools/landing-hero.json`.

</details>

© 2026 Small Lamp Software. All rights reserved. AgentMeter is an independent app, not affiliated with Anthropic, OpenAI, Google, GitHub or OpenCode.
