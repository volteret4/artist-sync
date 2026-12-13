"""Resuelve el MBID de un artista por nombre — necesario para poder seguirlo en
Muspy cuando viene de Airsonic/qBittorrent/Last.fm sin MBID conocido."""
import requests
import os
MB_WS = os.environ.get("MB_BASE_URL", "http://127.0.0.1:8800/ws/2")  # mb_proxy (~/gits/pollo/mb_proxy)

SEARCH_URL = MB_WS + "/artist/"


def search_mbid(artist_name, contact_email="admin@localhost"):
    headers = {"User-Agent": f"ArtistSync/1.0 ({contact_email})"}
    params = {"query": f"artist:{artist_name}", "fmt": "json", "limit": 1}
    resp = requests.get(SEARCH_URL, params=params, headers=headers, timeout=10)
    resp.raise_for_status()
    artists = resp.json().get("artists", [])
    if not artists:
        return None
    return artists[0].get("id")
