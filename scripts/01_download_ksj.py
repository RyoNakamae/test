"""
01_download_ksj.py
国土数値情報 N03（行政区域）2024年版をダウンロードし、
指定都道府県の GeoJSON（WGS84）を outputs/ に保存する。

使い方:
    python scripts/01_download_ksj.py
"""
import zipfile
import requests
import geopandas as gpd
from pathlib import Path

# 国土数値情報 N03 2024年版ダウンロードURL
# （MLIT サーバーは Referer ヘッダーが必要）
KSJ_N03_URL = (
    "https://nlftp.mlit.go.jp/ksj/gml/data/N03/N03-2024/N03-20240101_GML.zip"
)

DATA_DIR = Path(__file__).parent.parent / "data"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"

# 対象都道府県コード（N03_007 カラム）と出力ファイル名
PREF_CODE = "13"   # 東京都
PREF_NAME = "tokyo"


def download_ksj(url: str, dest: Path) -> Path:
    """国土数値情報 zip ファイルをダウンロードする。"""
    zip_path = dest / "N03-2024.zip"
    if zip_path.exists():
        print(f"既にダウンロード済み: {zip_path}")
        return zip_path

    headers = {
        "User-Agent": "Mozilla/5.0",
        # MLIT サーバーは Referer がないと 403 を返すことがある
        "Referer": "https://nlftp.mlit.go.jp/ksj/",
    }
    print(f"ダウンロード中: {url}")
    resp = requests.get(url, headers=headers, stream=True, timeout=120)
    resp.raise_for_status()

    with open(zip_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"保存完了: {zip_path}")
    return zip_path


def extract_and_filter(zip_path: Path, pref_code: str) -> gpd.GeoDataFrame:
    """zip を展開し、Shapefile を読み込んで都道府県でフィルタする。"""
    extract_dir = zip_path.parent / "extracted"
    extract_dir.mkdir(exist_ok=True)

    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(extract_dir)

    shp_files = list(extract_dir.rglob("*.shp"))
    if not shp_files:
        raise FileNotFoundError("zip 内に Shapefile が見つかりません")

    shp_path = shp_files[0]
    print(f"Shapefile 読み込み中: {shp_path}")
    gdf = gpd.read_file(shp_path, encoding="utf-8")
    print(f"全フィーチャ数: {len(gdf)}, CRS: {gdf.crs}")
    print(f"カラム: {list(gdf.columns)}")

    # N03_007: 行政区域コード（都道府県+市区町村の7桁コード）
    # 先頭2桁が都道府県コード
    pref_gdf = gdf[gdf["N03_007"].str.startswith(pref_code)].copy()
    print(f"都道府県コード {pref_code} のフィーチャ数: {len(pref_gdf)}")
    return pref_gdf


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

    zip_path = download_ksj(KSJ_N03_URL, DATA_DIR)
    gdf = extract_and_filter(zip_path, PREF_CODE)

    output_path = OUTPUTS_DIR / f"{PREF_NAME}_admin.geojson"
    save_geojson(gdf, output_path)

    print(f"\ngis-mcp での分析準備完了: {output_path}")
    print("次のステップ: Claude Code を起動し、gis-mcp で空間分析を実行")
