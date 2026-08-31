# 🎵 Discord Lyrics Status

Menampilkan **lirik lagu Spotify yang sedang diputar** secara real-time sebagai custom status Discord.

```
╔══════════════════════════════════════════════╗
║  🎵 Discord Lyrics Status                     ║
║     Spotify → Discord Custom Status           ║
╚══════════════════════════════════════════════╝

🎶 Now Playing: Shape of You — Ed Sheeran
   Album: ÷ (Deluxe)
  [00:04] The club isn't the best place to find a lover
  [00:08] So the bar is where I go
  [00:11] Me and my friends at the table doing shots
```

## ⚠️ Disclaimer

> **Selfbot Warning**: Script ini menggunakan Discord User Token untuk mengubah custom status.
> Ini secara teknis melanggar [Discord Terms of Service](https://discord.com/terms).
> Gunakan dengan **risiko sendiri**. Ada kemungkinan akun kena **ban**.

---

## 📋 Prasyarat

- **Python 3.10+**
- **Akun Spotify** (gratis/premium)
- **Akun Discord**

---

## 🚀 Setup

### 1. Clone & Install Dependencies

```bash
git clone <repo-url>
cd discord-lyrics-status
pip install -r requirements.txt
```

### 2. Buat Spotify Developer App

1. Buka [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Klik **"Create App"**
3. Isi:
   - **App Name**: `Discord Lyrics Status` (bebas)
   - **Redirect URI**: `http://localhost:8888/callback`
4. Setelah dibuat, copy **Client ID** dan **Client Secret**

### 3. Dapatkan Discord User Token

> ⚠️ **JANGAN PERNAH SHARE TOKEN INI KE SIAPA PUN!**

1. Buka **Discord** di browser (atau tekan `Ctrl+Shift+I` di app desktop)
2. Buka tab **Network**
3. Ketik sesuatu di chat mana saja
4. Cari request ke `messages` di Network tab
5. Lihat header **`Authorization`** — itu token kamu

**Cara alternatif (Console):**
1. Buka Discord di browser
2. Tekan `Ctrl+Shift+I` → tab **Console**
3. Paste:
   ```js
   (webpackChunkdiscord_app.push([[''],{},e=>{m=[];for(let c in e.c)m.push(e.c[c])}]),m).find(m=>m?.exports?.default?.getToken!==void 0).exports.default.getToken()
   ```
4. Copy hasil token yang muncul

### 4. Konfigurasi Environment

```bash
copy .env.example .env
```

Edit file `.env` dan isi:

```env
SPOTIFY_CLIENT_ID=abc123...
SPOTIFY_CLIENT_SECRET=def456...
DISCORD_TOKEN=MTk...
```

### 5. Jalankan!

```bash
python main.py
```

Saat pertama kali dijalankan, browser akan terbuka untuk **login Spotify** dan mengotorisasi app.
Setelah itu, token akan di-cache dan tidak perlu login lagi.

---

## ⚙️ Konfigurasi Opsional

| Variable | Default | Keterangan |
|---|---|---|
| `POLLING_INTERVAL` | `3` | Interval polling dalam detik |
| `STATUS_EMOJI` | `🎵` | Emoji di custom status |
| `IDLE_STATUS` | *(kosong)* | Status saat tidak ada lagu (kosong = clear) |
| `CLEAR_ON_PAUSE` | `true` | Tampilkan info pause atau clear status |

---

## 🔧 Troubleshooting

| Masalah | Solusi |
|---|---|
| `INVALID_CLIENT` saat login Spotify | Cek Client ID dan Secret |
| Lyrics tidak ditemukan | Tidak semua lagu punya synced lyrics |
| Status tidak berubah | Cek Discord Token masih valid |
| Rate limited | Tingkatkan `POLLING_INTERVAL` |

---

## 📁 Struktur Project

```
discord-lyrics-status/
├── main.py              # Entry point utama
├── config.py            # Konfigurasi & env vars
├── spotify_client.py    # Spotify API wrapper
├── lyrics_manager.py    # Fetch & parse synced lyrics
├── discord_status.py    # Update Discord custom status
├── requirements.txt     # Dependencies
├── .env.example         # Template credentials
└── .env                 # Credentials kamu (jangan commit!)
```
