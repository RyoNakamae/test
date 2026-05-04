"""
utils.py - Shared helpers for ArcGIS Online authentication and paths.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent
OUTPUTS_DIR = PROJECT_ROOT / "outputs"


def get_agol_connection():
    """Return authenticated GIS object using username/password from .env."""
    load_dotenv(PROJECT_ROOT / ".env")
    username = os.environ.get("ARCGIS_USERNAME")
    password = os.environ.get("ARCGIS_PASSWORD")
    if not username or not password:
        raise ValueError("ARCGIS_USERNAME / ARCGIS_PASSWORD が .env に設定されていません")

    from arcgis.gis import GIS
    gis = GIS("https://www.arcgis.com", username=username, password=password)
    print(f"ArcGIS Online に接続しました (ユーザー: {gis.properties.user.username})")
    return gis

