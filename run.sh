#!/bin/bash
# 使い方:
#   ./run.sh "投稿文"
#   ./run.sh "投稿文" --draft
#   ./run.sh "投稿文" --schedule "2026-05-05T10:00:00Z"
#   echo "投稿文" | ./run.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ ! -f "$SCRIPT_DIR/.env" ]; then
  echo "エラー: .env ファイルが見つかりません。.env.example をコピーして設定してください。" >&2
  exit 1
fi

if ! python3 -c "import httpx, dotenv" 2>/dev/null; then
  echo "依存パッケージをインストールしています..."
  pip3 install -q -r "$SCRIPT_DIR/requirements.txt"
fi

python3 "$SCRIPT_DIR/post_to_typefully.py" "$@"
