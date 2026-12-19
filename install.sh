#!/bin/sh
# AgentMeter installer.  curl -fsSL https://a-nkt.github.io/agentmeter/install.sh | sh
# Downloads the zip, checks its SHA-256, puts the app in /Applications (or ~/Applications) and opens it.
# No admin rights needed. Messages are in English, or Japanese when LANG starts with "ja".
set -eu
VERSION="1.0.0"
SHA256="c04b470092139f3df6e2c1f2c5ad34c0b0507f78abefd304e18e2816f4b52ea6"
BASE_URL="${AGENTMETER_BASE_URL:-https://github.com/A-nkt/agentmeter/releases/download/v1.0.0}"
ZIP="AgentMeter-${VERSION}.zip"

case "${LC_ALL:-${LANG:-}}" in ja*) JA=1 ;; *) JA= ;; esac
say() { if [ -n "$JA" ]; then echo "$1"; else echo "$2"; fi; }
die() { say "$1" "$2" >&2; exit 1; }

[ "$(uname -s)" = "Darwin" ] || die "AgentMeter は macOS 用です" "AgentMeter is for macOS"
major=$(sw_vers -productVersion | cut -d. -f1)
[ "${major}" -ge 13 ] || die "macOS 13 以降が必要です" "AgentMeter needs macOS 13 or later"

DEST="${AGENTMETER_INSTALL_DIR:-/Applications}"
if [ ! -w "${DEST}" ]; then DEST="${HOME}/Applications"; mkdir -p "${DEST}"; fi

TMP=$(mktemp -d)
trap 'rm -rf "${TMP}"' EXIT
say "AgentMeter ${VERSION} をダウンロードしています…" "Downloading AgentMeter ${VERSION}…"
curl -fsSL "${BASE_URL}/${ZIP}" -o "${TMP}/${ZIP}"
got=$(shasum -a 256 "${TMP}/${ZIP}" | cut -d' ' -f1)
if [ "${got}" != "${SHA256}" ]; then
  die "ダウンロードしたファイルが想定と違います（SHA-256 が一致しません）。中止します。" "The download does not match the expected SHA-256. Stopping."
fi
ditto -x -k "${TMP}/${ZIP}" "${TMP}/out"
# Quit a running copy before replacing it
osascript -e 'tell application id "local.agentmeter" to quit' >/dev/null 2>&1 || true
rm -rf "${DEST}/AgentMeter.app"
ditto "${TMP}/out/AgentMeter.app" "${DEST}/AgentMeter.app"
say "${DEST}/AgentMeter.app に入れました。" "Installed ${DEST}/AgentMeter.app."
# Terminal command (agentmeter --line / --json) in ~/.local/bin. Set AGENTMETER_NO_CLI=1 to skip.
case "${DEST}" in *'"'*|*'$'*|*'`'*|*'\\'*) AGENTMETER_NO_CLI=1 ;; esac
if [ -z "${AGENTMETER_NO_CLI:-}" ]; then
  BIN="${HOME}/.local/bin"
  mkdir -p "${BIN}"
  printf '#!/bin/sh\n# AgentMeter command (removed by uninstall.sh)\nexec "%s/AgentMeter.app/Contents/MacOS/AgentMeter" "$@"\n' "${DEST}" > "${BIN}/agentmeter"
  chmod +x "${BIN}/agentmeter"
  case ":${PATH}:" in
    *":${BIN}:"*) say "コマンド agentmeter も使えます（agentmeter --line、agentmeter --json）。" "You can also run: agentmeter --line, agentmeter --json" ;;
    *) say "コマンドは ${BIN}/agentmeter に置きました（PATH に ${BIN} を足すと agentmeter で使えます）。" "The command is at ${BIN}/agentmeter (add ${BIN} to your PATH to run it as agentmeter)." ;;
  esac
fi
if [ -z "${AGENTMETER_NO_OPEN:-}" ]; then
  open "${DEST}/AgentMeter.app"
  say "メニューバーに AgentMeter が出ます。終了はメニューの「AgentMeter を終了」です。" "AgentMeter is now in your menu bar. Quit it from its menu."
fi
