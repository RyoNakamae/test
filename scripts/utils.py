"""
utils.py - Shared helpers for ArcGIS Online authentication and paths.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.parent
OUTPUTS_DIR = PROJECT_ROOT / "outputs"


def get_agol_connection():
    """Return authenticated GIS object using API key from .env."""
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.environ.get("ARCGIS_API_KEY")
    if not api_key:
        raise ValueError("ARCGIS_API_KEY が .env に設定されていません")

    from arcgis.gis import GIS
    gis = GIS("https://www.arcgis.com", api_key=api_key)
    print(f"ArcGIS Online に接続しました (API Key)")
    return gis
