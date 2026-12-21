import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RESULT_DIR = BASE_DIR / "検索結果"
OUT_JSON = BASE_DIR / "index.json"

EXCLUDE_NAMES = {"検索結果一覧.txt", "検索結果一覧重複番号.txt"}


def count_poems(text: str) -> int:
  # 「収録首数: N」があればそれを優先、なければ「歌番号:」の件数を数える
  m = re.search(r"収録首数\s*[:：]\s*(\d+)", text)
  if m:
    return int(m.group(1))
  return len(re.findall(r"^(?:歌番号|番号|##\s*\d+)", text, flags=re.MULTILINE))


def main():
  if not RESULT_DIR.exists():
    print(f"エラー: {RESULT_DIR} が見つかりません。")
    return

  poets = []
  total_poems = 0

  for txt_path in sorted(RESULT_DIR.glob("*.txt")):
    if txt_path.name in EXCLUDE_NAMES:
      continue
    content = txt_path.read_text(encoding="utf-8-sig", errors="replace")
    poet_name = txt_path.stem
    count = count_poems(content)
    total_poems += count
    poets.append({
        "name": poet_name,
        "count": count,
        "file": f"検索結果/{txt_path.name}",
    })

  # 首数の多い順 → 名前順
  poets.sort(key=lambda x: (-x["count"], x["name"]))

  data = {
      "total_poets": len(poets),
      "total_poems": total_poems,
      "index_file": (
          "検索結果/検索結果一覧.txt"
          if (RESULT_DIR / "検索結果一覧.txt").exists()
          else ""
      ),
      "duplicate_file": (
          "検索結果/検索結果一覧重複番号.txt"
          if (RESULT_DIR / "検索結果一覧重複番号.txt").exists()
          else ""
      ),
      "poets": poets,
  }

  OUT_JSON.write_text(
      json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
  )
  print(f"完了: {OUT_JSON}")
  print(f"詠み人数: {len(poets)} / 総歌数: {total_poems}")


if __name__ == "__main__":
  main()
実行方法
sinkokin-site フォルダのアドレスバーに cmd と入力して Enter を押し、次を実行します。

Plaintext
python build_index_json.py