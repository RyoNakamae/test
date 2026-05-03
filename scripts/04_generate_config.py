"""
04_generate_config.py
ウェブアプリ用の設定ファイル webapp/config.js を生成する。
.env の ARCGIS_API_KEY と outputs/webmap_id.txt の値を埋め込む。

使い方:
    python scripts/04_generate_config.py

前提: scripts/03_create_webmap.py を実行済みで
      outputs/webmap_id.txt が存在すること。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from utils import OUTPUTS_DIR, PROJECT_ROOT

from dotenv import load_dotenv
import os

WEBAPP_DIR = PROJECT_ROOT / "webapp"

CONFIG_TEMPLATE = """\
// このファイルは 04_generate_config.py により自動生成されます
// リポジトリにはコミットしないでください（.gitignore 参照）
const APP_CONFIG = {{
  apiKey: "{api_key}",
  webMapId: "{webmap_id}",
  // 東京都の中心座標
  center: [139.69, 35.68],
  zoom: 10
}};
"""


def generate_config():
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.environ.get("ARCGIS_API_KEY", "")
    if not api_key:
        print("警告: ARCGIS_API_KEY が .env に設定されていません")

    id_file = OUTPUTS_DIR / "webmap_id.txt"
    if not id_file.exists():
        print(f"エラー: {id_file} が見つかりません")
        print("先に scripts/03_create_webmap.py を実行してください")
        sys.exit(1)

    webmap_id = id_file.read_text().strip()
    print(f"WebMap ID: {webmap_id}")

    config_path = WEBAPP_DIR / "config.js"
    config_path.write_text(
        CONFIG_TEMPLATE.format(api_key=api_key, webmap_id=webmap_id)
    )
    print(f"設定ファイルを生成しました: {config_path}")


if __name__ == "__main__":
    generate_config()
    print("\n次のステップ: ブラウザで webapp/index.html を開いてください")
