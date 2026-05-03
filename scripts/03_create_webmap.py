"""
03_create_webmap.py
公開済みの Feature Layer を使って ArcGIS Online 上にウェブマップを作成する。

使い方:
    python scripts/03_create_webmap.py

前提: scripts/02_upload_to_agol.py を実行済みで
      outputs/feature_layer_id.txt が存在すること。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from utils import get_agol_connection, OUTPUTS_DIR

WEBMAP_TITLE = "Tokyo Administrative Boundaries - KSJ Demo"
WEBMAP_TAGS = "Japan, KSJ, 国土数値情報, Tokyo, web map, demo"
WEBMAP_DESCRIPTION = (
    "国土数値情報 N03（行政区域）2024年版をもとにした東京都行政区域のウェブマップ。"
    "gis-mcp で空間分析し、ArcGIS Python API で作成。"
)

# 東京都の中心座標（緯度, 経度）
TOKYO_CENTER = [35.68, 139.69]
ZOOM_LEVEL = 10


def create_web_map(gis):
    """Feature Layer を追加したウェブマップを ArcGIS Online に保存する。"""
    id_file = OUTPUTS_DIR / "feature_layer_id.txt"
    if not id_file.exists():
        print(f"エラー: {id_file} が見つかりません")
        print("先に scripts/02_upload_to_agol.py を実行してください")
        sys.exit(1)

    fl_item_id = id_file.read_text().strip()
    fl_item = gis.content.get(fl_item_id)
    print(f"Feature Layer: {fl_item.title} (ID: {fl_item.id})")

    from arcgis.map import Map

    wm = Map(location=TOKYO_CENTER, zoom_level=ZOOM_LEVEL)

    # Feature Layer の全レイヤーをマップに追加
    for lyr in fl_item.layers:
        wm.content.add(lyr)
        print(f"レイヤー追加: {lyr.properties.name}")

    web_map_item = wm.save(
        item_properties={
            "title": WEBMAP_TITLE,
            "tags": WEBMAP_TAGS,
            "description": WEBMAP_DESCRIPTION,
            "snippet": "東京都行政区域ウェブマップ (国土数値情報 N03 2024)",
        }
    )

    print(f"\nウェブマップ作成完了!")
    print(f"  Item ID: {web_map_item.id}")
    print(f"  Item URL: {web_map_item.homepage}")
    print(f"  Map Viewer: https://www.arcgis.com/apps/mapviewer/index.html?webmap={web_map_item.id}")

    (OUTPUTS_DIR / "webmap_id.txt").write_text(web_map_item.id)
    return web_map_item


if __name__ == "__main__":
    gis = get_agol_connection()
    wm_item = create_web_map(gis)

    print("\n=== ワークフロー完了 ===")
    print("ArcGIS Online Map Viewer でウェブマップを確認してください:")
    print(f"  https://www.arcgis.com/apps/mapviewer/index.html?webmap={wm_item.id}")
