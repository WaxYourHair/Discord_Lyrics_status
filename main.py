"""
Discord Lyrics Status — Spotify Real-Time Lyrics
Menampilkan lirik lagu Spotify yang sedang diputar sebagai custom status Discord.
"""

import sys
import os
import io
import time
import signal

# Force unbuffered output + UTF-8 encoding untuk Windows
os.environ["PYTHONUNBUFFERED"] = "1"
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    os.system("")  # Enable ANSI escape codes

from colorama import init, Fore, Style

import config
from spotify_client import SpotifyClient
from lyrics_manager import LyricsManager
from discord_status import DiscordStatus

init(autoreset=True)


def log(msg):
    print(msg, flush=True)


def main():
    log(f"\n{Fore.CYAN}=============================================={Style.RESET_ALL}")
    log(f"  {Fore.WHITE}Discord Lyrics Status{Style.RESET_ALL}")
    log(f"  {Fore.WHITE}Spotify -> Discord Custom Status{Style.RESET_ALL}")
    log(f"{Fore.CYAN}=============================================={Style.RESET_ALL}\n")

    # Validate
    for var in ["SPOTIFY_CLIENT_ID", "SPOTIFY_CLIENT_SECRET", "DISCORD_TOKEN"]:
        if not getattr(config, var):
            log(f"{Fore.RED}[ERROR] {var} belum diisi di .env{Style.RESET_ALL}")
            sys.exit(1)

    log(f"{Fore.YELLOW}[INFO] Menghubungkan ke Spotify...{Style.RESET_ALL}")
    spotify = SpotifyClient()
    lyrics_mgr = LyricsManager()
    discord = DiscordStatus()

    log(f"{Fore.GREEN}[OK] Terhubung!{Style.RESET_ALL}")
    log(f"  Offset: +{config.LYRICS_OFFSET_MS}ms")
    log(f"{Fore.YELLOW}  Tekan Ctrl+C untuk berhenti.{Style.RESET_ALL}\n")

    # State
    last_line = None
    current_track_id = None
    current_track_name = ""
    current_artist = ""
    is_playing = False
    last_progress_ms = 0
    last_poll_time = 0.0
    poll_count = 0

    def shutdown(sig, frame):
        log(f"\n{Fore.YELLOW}[STOP] Menghentikan...{Style.RESET_ALL}")
        discord.clear_status()
        log(f"{Fore.GREEN}[OK] Status Discord sudah di-clear. Bye!{Style.RESET_ALL}")
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    SPOTIFY_POLL_EVERY = 3  # Poll Spotify API setiap 3 detik
    TICK = 0.5              # Cek lirik lokal setiap 0.5 detik

    while True:
        try:
            now = time.time()

            # ===== Poll Spotify API setiap SPOTIFY_POLL_EVERY detik =====
            if now - last_poll_time >= SPOTIFY_POLL_EVERY:
                last_poll_time = now
                poll_count += 1
                track = spotify.get_current_track()

                if track is None:
                    if current_track_id is not None:
                        discord.clear_status()
                        last_line = None
                    current_track_id = None
                    is_playing = False
                    if poll_count % 10 == 1:  # Log setiap 10 poll (~30 detik)
                        log(f"  {Fore.BLUE}[IDLE] Tidak ada lagu diputar. Menunggu...{Style.RESET_ALL}")
                    time.sleep(TICK)
                    continue

                # Update state dari Spotify
                last_progress_ms = track["progress_ms"]
                last_poll_time = now  # reset waktu referensi
                is_playing = track["is_playing"]

                if not is_playing:
                    if last_line is not None:
                        fallback = f"|| {track['name']} -- {track['artist']}"
                        discord.set_status(fallback, config.STATUS_EMOJI)
                        log(f"{Fore.YELLOW}[PAUSE] {fallback}{Style.RESET_ALL}")
                        last_line = None
                    current_track_id = track["track_id"]
                    current_track_name = track["name"]
                    current_artist = track["artist"]
                    time.sleep(TICK)
                    continue

                # Lagu baru
                if track["track_id"] != current_track_id:
                    current_track_id = track["track_id"]
                    current_track_name = track["name"]
                    current_artist = track["artist"]
                    log(f"\n{Fore.MAGENTA}[NOW PLAYING] {track['name']} -- {track['artist']}{Style.RESET_ALL}")
                    log(f"   Album: {track['album']}")
                    lyrics_mgr.fetch_lyrics(track["name"], track["artist"], track["track_id"])
                    last_line = None

            # ===== Interpolasi lokal: hitung progress tanpa API call =====
            if current_track_id and is_playing:
                elapsed_ms = (now - last_poll_time) * 1000
                estimated_progress = last_progress_ms + elapsed_ms + config.LYRICS_OFFSET_MS

                current_line = lyrics_mgr.get_current_line(current_track_id, int(estimated_progress))

                if current_line:
                    if current_line != last_line:
                        result = discord.set_status(current_line, config.STATUS_EMOJI)
                        mins = int(estimated_progress) // 60_000
                        secs = (int(estimated_progress) % 60_000) // 1_000
                        tag = "OK" if result else "FAIL"
                        log(f"  {Fore.CYAN}[{mins:02d}:{secs:02d}]{Style.RESET_ALL} [{tag}] {current_line}")
                        last_line = current_line
                elif last_line is None:
                    fallback = f"{current_track_name} -- {current_artist}"
                    discord.set_status(fallback, config.STATUS_EMOJI)
                    log(f"  {Fore.YELLOW}(no lyrics) {fallback}{Style.RESET_ALL}")
                    last_line = fallback

        except Exception as e:
            log(f"{Fore.RED}[ERROR] {e}{Style.RESET_ALL}")

        time.sleep(TICK)


if __name__ == "__main__":
    main()
