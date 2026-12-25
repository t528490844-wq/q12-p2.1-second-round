#!/bin/bash
# gist_upload.sh — 用设备 git credential manager 的 GitHub 凭据创建公开 gist（凭据零回显）。
set -e
cd /c/Users/SHAONVDEMENG/Desktop/Jarvis/deliver/v035/s151/Q12-P2.1-Second-Round-Full-Proof-Attack

CRED=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill 2>/dev/null || true)
TOKEN=$(printf "%s" "$CRED" | grep -E "^password=" | cut -d= -f2-)
USER=$(printf "%s" "$CRED" | grep -E "^username=" | cut -d= -f2-)
if [ -z "$TOKEN" ]; then
  echo "RESULT: no github credential in manager"
  exit 2
fi
echo "RESULT: credential found for user=$USER (token hidden)"

# 创建 gist（单文件，公开）
RESP=$(curl -sS -m 60 -X POST https://api.github.com/gists \
  -H "Authorization: token $TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -d @<(python -c "
import io, json
body = io.open('GPT-REPORT-ALL.md', encoding='utf-8').read()
print(json.dumps({'description': 'Q12-P2.1 Second-Round Full-Proof-Attack reports (research-validation only; not production certificates)', 'public': True, 'files': {'Q12-P2.1-REPORT-ALL.md': {'content': body}}}))
")
HTML_URL=$(printf "%s" "$RESP" | python -c "import sys, json; d=json.load(sys.stdin); print(d.get('html_url') or d.get('message') or 'unknown')")
RAW_URL=$(printf "%s" "$RESP" | python -c "import sys, json; d=json.load(sys.stdin); g=d.get('files') or {}; f=g.get('Q12-P2.1-REPORT-ALL.md') or {}; print(f.get('raw_url') or 'no-raw')")
echo "GIST_HTML: $HTML_URL"
echo "GIST_RAW:  $RAW_URL"
