#!/bin/sh
# Removes AgentMeter.  curl -fsSL https://a-nkt.github.io/agentmeter/uninstall.sh | sh
# Restores Claude Code's status line and removes AgentMeter's Claude Code hooks, quits the app, removes the app and the command.
# Set AGENTMETER_PURGE=1 to also delete history and settings.
set -eu
case "${LC_ALL:-${LANG:-}}" in ja*) JA=1 ;; *) JA= ;; esac
say() { if [ -n "$JA" ]; then echo "$1"; else echo "$2"; fi; }
for APP in "/Applications/AgentMeter.app" "${HOME}/Applications/AgentMeter.app"; do
  [ -d "${APP}" ] || continue
  "${APP}/Contents/MacOS/AgentMeter" --statusline uninstall >/dev/null 2>&1 || true
  osascript -e 'tell application id "local.agentmeter" to quit' >/dev/null 2>&1 || true
  sleep 1
  rm -rf "${APP}"
  say "${APP} を消しました。" "Removed ${APP}."
done
BIN="${HOME}/.local/bin/agentmeter"
if [ -f "${BIN}" ] && grep -q AgentMeter "${BIN}" 2>/dev/null; then rm -f "${BIN}"; say "${BIN} を消しました。" "Removed ${BIN}."; fi
if [ -n "${AGENTMETER_PURGE:-}" ]; then
  rm -rf "${HOME}/.agentmeter" "${HOME}/Library/Application Support/AgentMeter"
  defaults delete local.agentmeter >/dev/null 2>&1 || true
  say "履歴と設定も消しました。" "Also removed history and settings."
else
  say "履歴と設定は残しています（~/Library/Application Support/AgentMeter）。消すなら AGENTMETER_PURGE=1 を付けて実行してください。" \
      "History and settings were kept (~/Library/Application Support/AgentMeter). Run with AGENTMETER_PURGE=1 to remove them too."
fi
say "ログイン項目に残っていれば、システム設定 › 一般 › ログイン項目 から外してください。" "If AgentMeter is still listed, remove it in System Settings › General › Login Items."
