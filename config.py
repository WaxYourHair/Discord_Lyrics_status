import os
from dotenv import load_dotenv

load_dotenv()

# === Spotify ===
SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "")
SPOTIFY_REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:8888/callback")

# === Discord ===
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")

# === Settings ===
POLLING_INTERVAL = int(os.getenv("POLLING_INTERVAL", "1"))       # detik antara setiap poll
LYRICS_OFFSET_MS = int(os.getenv("LYRICS_OFFSET_MS", "5000"))    # offset lirik (ms) untuk kompensasi delay
STATUS_EMOJI = os.getenv("STATUS_EMOJI", "🎵")                   # emoji di custom status
IDLE_STATUS = os.getenv("IDLE_STATUS", "")                        # status saat tidak ada lagu
CLEAR_ON_PAUSE = os.getenv("CLEAR_ON_PAUSE", "true").lower() == "true"
