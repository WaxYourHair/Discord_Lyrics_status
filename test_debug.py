"""Test script untuk debug koneksi Spotify dan Discord."""
import sys
import os
os.environ["PYTHONUNBUFFERED"] = "1"

from dotenv import load_dotenv
load_dotenv()

import requests
import spotipy
from spotipy.oauth2 import SpotifyOAuth

print("=" * 50, flush=True)
print("DEBUG TEST", flush=True)
print("=" * 50, flush=True)

# 1. Cek .env values
print(f"\n[1] Cek .env values:", flush=True)
client_id = os.getenv("SPOTIFY_CLIENT_ID", "")
client_secret = os.getenv("SPOTIFY_CLIENT_SECRET", "")
discord_token = os.getenv("DISCORD_TOKEN", "")
redirect_uri = os.getenv("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:8888/callback")

print(f"  SPOTIFY_CLIENT_ID: {client_id[:8]}...{client_id[-4:]}" if client_id else "  SPOTIFY_CLIENT_ID: KOSONG!", flush=True)
print(f"  SPOTIFY_CLIENT_SECRET: {client_secret[:8]}...{client_secret[-4:]}" if client_secret else "  SPOTIFY_CLIENT_SECRET: KOSONG!", flush=True)
print(f"  DISCORD_TOKEN: {discord_token[:10]}...{discord_token[-4:]}" if discord_token else "  DISCORD_TOKEN: KOSONG!", flush=True)
print(f"  REDIRECT_URI: {redirect_uri}", flush=True)

# 2. Test Spotify
print(f"\n[2] Test Spotify API...", flush=True)
try:
    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
        scope="user-read-currently-playing user-read-playback-state",
        cache_path=".spotify_cache",
    ))
    print("  OAuth OK!", flush=True)
    
    data = sp.current_playback()
    if data is None:
        print("  current_playback() = None (tidak ada lagu diputar atau Spotify tidak aktif)", flush=True)
    else:
        print(f"  currently_playing_type: {data.get('currently_playing_type')}", flush=True)
        print(f"  is_playing: {data.get('is_playing')}", flush=True)
        print(f"  progress_ms: {data.get('progress_ms')}", flush=True)
        item = data.get("item")
        if item:
            print(f"  track: {item.get('name')}", flush=True)
            artists = ", ".join(a["name"] for a in item.get("artists", []))
            print(f"  artist: {artists}", flush=True)
        else:
            print(f"  item: None", flush=True)
        print(f"  device: {data.get('device', {}).get('name', 'unknown')}", flush=True)
except Exception as e:
    print(f"  ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc()

# 3. Test Discord
print(f"\n[3] Test Discord API...", flush=True)
try:
    headers = {
        "Authorization": discord_token,
        "Content-Type": "application/json",
    }
    
    # Test: get current user
    resp = requests.get("https://discord.com/api/v9/users/@me", headers=headers)
    print(f"  GET /users/@me status: {resp.status_code}", flush=True)
    if resp.status_code == 200:
        user = resp.json()
        print(f"  Username: {user.get('username')}#{user.get('discriminator')}", flush=True)
    else:
        print(f"  Response: {resp.text[:300]}", flush=True)

    # Test: set custom status
    payload = {"custom_status": {"text": "Test dari script!", "emoji_name": "🎵"}}
    resp2 = requests.patch("https://discord.com/api/v9/users/@me/settings", json=payload, headers=headers)
    print(f"  PATCH custom_status status: {resp2.status_code}", flush=True)
    if resp2.status_code == 200:
        print(f"  Custom status berhasil di-set ke: 'Test dari script!'", flush=True)
        print(f"  Cek Discord kamu sekarang!", flush=True)
    else:
        print(f"  Response: {resp2.text[:300]}", flush=True)

except Exception as e:
    print(f"  ERROR: {e}", flush=True)
    import traceback
    traceback.print_exc()

print(f"\n{'=' * 50}", flush=True)
print("SELESAI", flush=True)
