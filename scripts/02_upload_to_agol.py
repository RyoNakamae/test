"""
02_upload_to_agol.py
処理済み GeoJSON を ArcGIS Online にアップロードし、
Hosted Feature Layer として公開する。

使い方:
    python scripts/02_upload_to_agol.py

前提: scripts/01_download_ksj.py を実行済みで
      outputs/tokyo_admin.geojson が存在すること。
"""
import sys
from pathlib import Path

# scripts/ から utils をインポートできるようにパスを追加
sys.path.insert(0, str(Path(__file__).parent))
from utils import get_agol_connection, OUTPUTS_DIR

# アップロードするファイル（gis-mcp で加工済みのファイルがあればそちらを優先）
DISSOLVED_GEOJSON = OUTPUTS_DIR / "tokyo_dissolved.geojson"
RAW_GEOJSON = OUTPUTS_DIR / "tokyo_admin.geojson"

ITEM_TITLE = "Tokyo Administrative Boundaries (KSJ N03 2024)"
ITEM_TAGS = "Japan, KSJ, 国土数値情報, 行政区域, Tokyo, demo"
ITEM_DESCRIPTION = (
    "東京都の行政区域ポリゴン。国土数値情報 N03（行政区域）2024年版を "
    "gis-mcp で処理し、ArcGIS Python API でアップロード。"
)


def upload_and_publish(gis, geojson_path: Path):
    """GeoJSON をアップロードして Hosted Feature Layer を公開する。"""
    print(f"アップロード対象: {geojson_path}")

    item_props = {
        "title": ITEM_TITLE,
        "type": "GeoJson",   # ArcGIS Online が認識するタイプ名（J は大文字）
        "tags": ITEM_TAGS,
        "description": ITEM_DESCRIPTION,
        "snippet": "東京都行政区域 (国土数値情報 N03 2024)",
    }

    geojson_item = gis.content.add(
        item_properties=item_props,
        data=str(geojson_path),
    )
    print(f"アップロード完了 - Item ID: {geojson_item.id}")
    print(f"Item URL: {geojson_item.homepage}")

    print("Feature Service として公開中...")
    feature_layer_item = geojson_item.publish()
    print(f"Feature Service 公開完了 - Item ID: {feature_layer_item.id}")
    print(f"Feature Service URL: {feature_layer_item.url}")

    feature_layer_item.update({
        "tags": ITEM_TAGS,
        "description": ITEM_DESCRIPTION,
    })

    # 次のスクリプトのために Item ID を保存
    id_file = OUTPUTS_DIR / "feature_layer_id.txt"
    id_file.write_text(feature_layer_item.id)
    print(f"Feature Layer Item ID を保存: {id_file}")

    return feature_layer_item


if __name__ == "__main__":
    # gis-mcp で加工済みファイルがあればそちらを使う
    geojson_path = DISSOLVED_GEOJSON if DISSOLVED_GEOJSON.exists() else RAW_GEOJSON
    if not geojson_path.exists():
        print(f"エラー: {geojson_path} が見つかりません")
        print("先に scripts/01_download_ksj.py を実行してください")
        sys.exit(1)

    gis = get_agol_connection()
    fl_item = upload_and_publish(gis, geojson_path)

    print(f"\nArcGIS Online で確認:")
    print(f"  {fl_item.homepage}")
    print("\n次のステップ: python scripts/03_create_webmap.py")
