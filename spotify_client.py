import spotipy
from spotipy.oauth2 import SpotifyOAuth
import config


class SpotifyClient:
    """Wrapper untuk Spotify Web API — mengambil info lagu yang sedang diputar."""

    SCOPE = "user-read-currently-playing user-read-playback-state"

    def __init__(self):
        self._sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
            client_id=config.SPOTIFY_CLIENT_ID,
            client_secret=config.SPOTIFY_CLIENT_SECRET,
            redirect_uri=config.SPOTIFY_REDIRECT_URI,
            scope=self.SCOPE,
            cache_path=".spotify_cache",
        ))
        self._last_track_id: str | None = None

    # ------------------------------------------------------------------
    def get_current_track(self) -> dict | None:
        """
        Return info lagu yang sedang diputar, atau None jika idle.

        Returns dict:
            {
                "track_id":    str,
                "name":        str,
                "artist":      str,
                "album":       str,
                "progress_ms": int,
                "duration_ms": int,
                "is_playing":  bool,
                "changed":     bool,   # True jika lagu berubah sejak poll terakhir
            }
        """
        try:
            data = self._sp.current_playback()
        except Exception as e:
            print(f"  [Spotify] Error polling playback: {e}")
            return None

        if not data or data.get("currently_playing_type") != "track":
            self._last_track_id = None
            return None

        item = data["item"]
        track_id = item["id"]
        changed = track_id != self._last_track_id
        self._last_track_id = track_id

        return {
            "track_id": track_id,
            "name": item["name"],
            "artist": ", ".join(a["name"] for a in item["artists"]),
            "album": item["album"]["name"],
            "progress_ms": data.get("progress_ms", 0),
            "duration_ms": item.get("duration_ms", 0),
            "is_playing": data.get("is_playing", False),
            "changed": changed,
        }
