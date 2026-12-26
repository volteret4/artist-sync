"""Resuelve el MBID de un artista por nombre — necesario para poder seguirlo en
Muspy cuando viene de Airsonic/qBittorrent/Last.fm sin MBID conocido."""
import requests
import os
MB_WS = os.environ.get("MB_BASE_URL", "http://127.0.0.1:8800/ws/2")  # mb_proxy (~/gits/pollo/mb_proxy)

SEARCH_URL = MB_WS + "/artist/"
LOCAL_URL = MB_WS.rsplit("/ws/2", 1)[0] + "/local/artist"  # índice nombre -> MBID del proxy


def _local_mbid(artist_name, headers):
    """MBID del índice local de mb_proxy, sin gastar llamadas a MusicBrainz.
    None si no está, hay homónimos o el proxy no contesta."""
    try:
        resp = requests.get(LOCAL_URL, params={"name": artist_name, "local_only": "1"},
                            headers=headers, timeout=10)
        data = resp.json() if resp.status_code == 200 else {}
    except (requests.RequestException, ValueError):
        return None
    return None if data.get("ambiguous") else data.get("mbid")


def search_mbid(artist_name, contact_email="admin@localhost"):
    headers = {"User-Agent": f"ArtistSync/1.0 ({contact_email})"}
    mbid = _local_mbid(artist_name, headers)
    if mbid:
        return mbid
    params = {"query": f"artist:{artist_name}", "fmt": "json", "limit": 1}
    resp = requests.get(SEARCH_URL, params=params, headers=headers, timeout=600)  # puede esperar turno en la cola
    resp.raise_for_status()
    artists = resp.json().get("artists", [])
    if not artists:
        return None
    return artists[0].get("id")
