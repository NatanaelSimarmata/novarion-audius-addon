# Audius Addon untuk NovarioN

Addon sumber musik untuk NovarioN yang mencari trek publik di
[Audius](https://audius.co) lewat API publik resminya. Trek di Audius
diunggah oleh artisnya sendiri. Hanya trek yang bisa diputar bebas yang
dikembalikan; trek terkunci (gated) dilewati. Label kualitas di NovarioN
selalu ditentukan dari header berkas, bukan dari klaim addon ini.

Penulis: Novarion Cosmos. Lisensi: MIT (lihat `LICENSE`). Musik tetap milik
artis pengunggahnya.

## Menjalankan

Butuh Python 3.9 atau lebih baru. Tidak ada dependensi lain.

```bash
python3 server.py
```

Server berjalan di `http://127.0.0.1:8713`. Alamat manifest:
`http://127.0.0.1:8713/manifest.json`.

Pengaturan lewat environment variable:

| Variable | Bawaan | Keterangan |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | Alamat dengar. Isi `0.0.0.0` untuk jaringan rumah. |
| `PORT` | `8713` | Port server. |
| `AUDIUS_HOST` | `https://discoveryprovider.audius.co` | Node API Audius yang dipakai. |
| `AUDIUS_APP_NAME` | `NovarioN` | Nama aplikasi yang dikirim ke API Audius. |

## Memasang di NovarioN

1. Jalankan server ini di komputer atau server milikmu.
2. Di NovarioN buka Pengaturan, lalu Sumber.
3. Tempel alamat manifest, misalnya
   `http://192.168.1.10:8713/manifest.json` (ganti dengan alamat IP
   komputermu di jaringan rumah), lalu ketuk Tes sambungan.
4. Beberapa addon bisa ditempel sekaligus, pisah koma; dicoba berurutan.

Untuk akses dari luar rumah, pasang di belakang reverse proxy HTTPS milikmu
sendiri. Jangan membuka port ini langsung ke internet tanpa HTTPS.

## Cara kerja

- `GET /manifest.json` — identitas addon. Kualitasnya satu opsi: MP3,
  sesuai yang disediakan Audius. Unduhan dimatikan (`allowDownloads: 0`).
- `GET /search?q=judul+artis` — mencari lewat
  `/v1/tracks/search` di node Audius, membuang trek yang tidak bisa
  diputar atau terkunci.
- `GET /stream/{id}` — mengembalikan URL stream resmi Audius untuk trek
  itu; URL tersebut mengalihkan ke berkas MP3-nya.

## Tes

```bash
python3 test_addon.py
```

Tes menjalankan server, lalu memeriksa manifest, pencarian, dan stream
sungguhan ke Audius.

## Batasan

- Katalognya unggahan artis independen, bukan katalog komersial. Lagu
  populer umumnya tidak ada; bila tidak cocok, NovarioN lanjut ke sumber
  berikutnya.
- Audius menyediakan MP3, bukan lossless. Addon ini tidak menjanjikan
  kualitas di atas itu.
