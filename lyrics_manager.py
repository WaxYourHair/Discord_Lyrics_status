import re
import syncedlyrics


class LyricsManager:
    """Mengambil synced lyrics dan menentukan baris aktif berdasarkan timestamp."""

    def __init__(self):
        # Cache: track_id -> list of (timestamp_ms, text)
        self._cache: dict[str, list[tuple[int, str]]] = {}

    # ------------------------------------------------------------------
    @staticmethod
    def _parse_lrc(lrc_text: str) -> list[tuple[int, str]]:
        """
        Parse teks LRC menjadi list of (timestamp_ms, lyric_line).

        Format LRC:  [mm:ss.xx] Lirik baris ini
        """
        lines: list[tuple[int, str]] = []
        pattern = re.compile(r"\[(\d{1,3}):(\d{2})\.(\d{2,3})\]\s*(.*)")

        for raw_line in lrc_text.splitlines():
            m = pattern.match(raw_line.strip())
            if not m:
                continue
            minutes, seconds, frac, text = m.groups()
            # Normalisasi frac ke milidetik
            if len(frac) == 2:
                ms_frac = int(frac) * 10
            else:
                ms_frac = int(frac)
            timestamp_ms = int(minutes) * 60_000 + int(seconds) * 1_000 + ms_frac
            lines.append((timestamp_ms, text.strip()))

        lines.sort(key=lambda x: x[0])
        return lines

    # ------------------------------------------------------------------
    def fetch_lyrics(self, track_name: str, artist: str, track_id: str) -> bool:
        """
        Ambil synced lyrics dan simpan di cache.
        Return True jika berhasil, False jika tidak ditemukan.
        """
        if track_id in self._cache:
            return len(self._cache[track_id]) > 0

        query = f"{track_name} {artist}"
        print(f"  [Lyrics] Mencari lirik untuk: {query}")

        try:
            lrc = syncedlyrics.search(query, synced_only=True)
        except Exception as e:
            print(f"  [Lyrics] Error: {e}")
            lrc = None

        if lrc:
            parsed = self._parse_lrc(lrc)
            self._cache[track_id] = parsed
            print(f"  [Lyrics] Ditemukan {len(parsed)} baris synced lyrics")
            return len(parsed) > 0
        else:
            self._cache[track_id] = []
            print("  [Lyrics] Synced lyrics tidak ditemukan")
            return False

    # ------------------------------------------------------------------
    def get_current_line(self, track_id: str, progress_ms: int) -> str | None:
        """
        Return baris lirik yang aktif berdasarkan progress_ms.
        Return None jika tidak ada lyrics.
        """
        lines = self._cache.get(track_id, [])
        if not lines:
            return None

        current_line = ""
        for timestamp_ms, text in lines:
            if timestamp_ms <= progress_ms:
                current_line = text
            else:
                break

        return current_line if current_line else None

    # ------------------------------------------------------------------
    def clear_cache(self):
        """Bersihkan semua cache."""
        self._cache.clear()
