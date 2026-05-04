#!/usr/bin/env python3
"""
Claude Code → Typefully 投稿スクリプト

使い方:
  echo "投稿文" | python post_to_typefully.py
  python post_to_typefully.py "投稿文"
  python post_to_typefully.py "投稿文" --schedule "2026-05-05T10:00:00Z"
  python post_to_typefully.py "投稿文" --draft   # 下書き保存
"""

import argparse
import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("TYPEFULLY_API_KEY")
SOCIAL_SET_ID = os.environ.get("TYPEFULLY_SOCIAL_SET_ID")
API_BASE = "https://api.typefully.com/v2"


def get_social_set_id() -> str:
    """social_set_id が未設定の場合、APIから最初のものを取得する"""
    resp = httpx.get(
        f"{API_BASE}/social-sets",
        headers={"Authorization": f"Bearer {API_KEY}"},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    sets = data if isinstance(data, list) else data.get("data", [])
    if not sets:
        raise RuntimeError("Typefully にソーシャルセットが見つかりません")
    return str(sets[0]["id"])


def post_draft(text: str, schedule: str | None = None) -> dict:
    """
    Typefully に下書き or 予約投稿を作成する

    schedule:
      None           → 下書き保存
      "next-free-slot" → 次の空きスロットに予約
      "now"          → 即時投稿
      ISO 8601文字列  → 指定日時に予約 (例: "2026-05-05T10:00:00Z")
    """
    if not API_KEY:
        raise RuntimeError("環境変数 TYPEFULLY_API_KEY が設定されていません")

    social_set_id = SOCIAL_SET_ID or get_social_set_id()

    payload: dict = {
        "platforms": {
            "x": {
                "enabled": True,
                "posts": [{"text": text}],
            }
        }
    }

    if schedule:
        payload["publish_at"] = schedule

    resp = httpx.post(
        f"{API_BASE}/social-sets/{social_set_id}/drafts",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json=payload,
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    parser = argparse.ArgumentParser(description="投稿文を Typefully に送る")
    parser.add_argument("text", nargs="?", help="投稿文（省略時は stdin から読む）")
    parser.add_argument("--schedule", help='予約日時 (ISO 8601) / "next-free-slot" / "now"')
    parser.add_argument("--draft", action="store_true", help="下書き保存（--schedule を無視）")
    args = parser.parse_args()

    text = args.text or sys.stdin.read().strip()
    if not text:
        parser.error("投稿文を引数または stdin で渡してください")

    schedule = None if args.draft else (args.schedule or "next-free-slot")

    try:
        result = post_draft(text, schedule=schedule)
    except httpx.HTTPStatusError as e:
        print(f"APIエラー {e.response.status_code}: {e.response.text}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as e:
        print(f"エラー: {e}", file=sys.stderr)
        sys.exit(1)

    draft_id = result.get("id", "不明")
    status = "下書き保存" if not schedule else f"予約投稿 ({schedule})"
    print(f"✓ {status} 完了 (draft_id: {draft_id})")


if __name__ == "__main__":
    main()
