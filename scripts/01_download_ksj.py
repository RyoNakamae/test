"""
01_download_ksj.py
東京都の行政区域データをダウンロードし、GeoJSON（WGS84）を outputs/ に保存する。

データソース優先順位:
  1. 国土数値情報 N03（MLIT）- 本来の正式ソース
     https://nlftp.mlit.go.jp/ksj/
  2. dataofjapan/land（GitHub）- MLIT 未接続時のフォールバック

使い方:
    python scripts/01_download_ksj.py
"""
import requests
import geopandas as gpd
from pathlib import Path

# 国土数値情報 N03 2024年版（MLIT）
KSJ_N03_URL = (
    "https://nlftp.mlit.go.jp/ksj/gml/data/N03/N03-2024/N03-20240101_GML.zip"
)
KSJ_N03_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": "https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-v3_1.html",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# フォールバック: 東京都区部ポリゴン（GitHub）
FALLBACK_URL = (
    "https://raw.githubusercontent.com/dataofjapan/land/master/tokyo.geojson"
)

DATA_DIR = Path(__file__).parent.parent / "data"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"
PREF_NAME = "tokyo"


def try_download_ksj() -> gpd.GeoDataFrame | None:
    """国土数値情報 N03 zip をダウンロードして東京のみ抽出する。失敗時は None を返す。"""
    import zipfile

    zip_path = DATA_DIR / "N03-2024.zip"
    if not zip_path.exists():
        print(f"国土数値情報からダウンロード試行中: {KSJ_N03_URL}")
        try:
            resp = requests.get(
                KSJ_N03_URL, headers=KSJ_N03_HEADERS, stream=True, timeout=30
            )
            resp.raise_for_status()
            with open(zip_path, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"ダウンロード完了: {zip_path}")
        except Exception as e:
            print(f"国土数値情報へのアクセス失敗: {e}")
            return None

    extract_dir = DATA_DIR / "extracted"
    extract_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(extract_dir)

    shp_files = list(extract_dir.rglob("*.shp"))
    if not shp_files:
        return None

    gdf = gpd.read_file(shp_files[0], encoding="utf-8")
    print(f"全フィーチャ数: {len(gdf)}, CRS: {gdf.crs}")
    print(f"カラム: {list(gdf.columns)}")

    # N03_007 の先頭2桁が都道府県コード（東京=13）
    tokyo = gdf[gdf["N03_007"].str.startswith("13")].copy()
    # N03_004: 市区町村名 → 表示名として name カラムに統一
    tokyo["name"] = tokyo["N03_004"].fillna(tokyo["N03_003"])
    tokyo["source"] = "国土数値情報 N03 2024"
    print(f"東京フィーチャ数: {len(tokyo)}")
    return tokyo


def download_fallback() -> gpd.GeoDataFrame:
    """GitHub の東京区境界データを取得する（フォールバック）。"""
    print(f"フォールバックソースから取得中: {FALLBACK_URL}")
    resp = requests.get(FALLBACK_URL, timeout=60)
    resp.raise_for_status()

    geojson_path = DATA_DIR / "tokyo_fallback.geojson"
    geojson_path.write_bytes(resp.content)

    gdf = gpd.read_file(geojson_path)
    print(f"フィーチャ数: {len(gdf)}, CRS: {gdf.crs}")
    print(f"カラム: {list(gdf.columns)}")

    # このファイルは CRS が EPSG:900913 と宣言されているが、
    # 実際の座標値は WGS84（経度約139、緯度約35）なので上書きする
    if gdf.crs and gdf.crs.to_epsg() == 900913:
        gdf = gdf.set_crs(4326, allow_override=True)
        print("CRS 宣言を EPSG:4326 (WGS84) に修正しました")

    # N03 フォーマットに合わせてカラムを統一
    gdf["name"] = gdf["ward_ja"]
    gdf["source"] = "dataofjapan/land (GitHub)"
    print(f"取得完了: {len(gdf)} フィーチャ")
    return gdf


def save_geojson(gdf: gpd.GeoDataFrame, output_path: Path) -> Path:
    """WGS84（EPSG:4326）に変換して GeoJSON として保存する。

    ArcGIS Online への直接アップロードは WGS84 が必要。
    """
    gdf_wgs84 = gdf.to_crs(epsg=4326)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    gdf_wgs84.to_file(output_path, driver="GeoJSON")
    print(f"GeoJSON 保存完了: {output_path} ({len(gdf_wgs84)} フィーチャ)")
    return output_path


if __name__ == "__main__":
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUTS_DIR.mkdir(exist_ok=True)

    gdf = try_download_ksj()
    if gdf is None:
        print("→ フォールバックソースを使用します")
        gdf = download_fallback()

    output_path = OUTPUTS_DIR / f"{PREF_NAME}_admin.geojson"
    save_geojson(gdf, output_path)

    print(f"\n[データソース] {gdf['source'].iloc[0]}")
    print(f"gis-mcp での分析準備完了: {output_path}")
    print("次のステップ: Claude Code を起動し、gis-mcp で空間分析を実行")
