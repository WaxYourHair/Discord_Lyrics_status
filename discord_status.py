import requests
import config


class DiscordStatus:
    """Mengubah custom status Discord menggunakan user token."""

    API_URL = "https://discord.com/api/v9/users/@me/settings"

    def __init__(self):
        self._token = config.DISCORD_TOKEN
        self._headers = {
            "Authorization": self._token,
            "Content-Type": "application/json",
        }
        self._current_text: str | None = None  # track status terakhir yang di-set

    # ------------------------------------------------------------------
    def set_status(self, text: str, emoji_name: str | None = None) -> bool:
        """
        Set custom status Discord.
        Return True jika berhasil.
        """
        # Jangan update jika teks sama persis (hemat rate limit)
        if text == self._current_text:
            return True

        # Discord custom status max 128 karakter
        if len(text) > 128:
            text = text[:125] + "..."

        payload: dict = {
            "custom_status": {
                "text": text,
            }
        }
        if emoji_name:
            payload["custom_status"]["emoji_name"] = emoji_name

        try:
            resp = requests.patch(self.API_URL, json=payload, headers=self._headers)
            if resp.status_code == 200:
                self._current_text = text
                return True
            elif resp.status_code == 429:
                # Rate limited
                retry_after = resp.json().get("retry_after", 5)
                print(f"  [Discord] Rate limited! Retry setelah {retry_after}s")
                return False
            else:
                print(f"  [Discord] Error {resp.status_code}: {resp.text[:200]}")
                return False
        except Exception as e:
            print(f"  [Discord] Request error: {e}")
            return False

    # ------------------------------------------------------------------
    def clear_status(self) -> bool:
        """Hapus custom status Discord."""
        payload = {"custom_status": None}
        try:
            resp = requests.patch(self.API_URL, json=payload, headers=self._headers)
            self._current_text = None
            return resp.status_code == 200
        except Exception as e:
            print(f"  [Discord] Error clearing status: {e}")
            return False
