# Musyang · Kabinet Ar-Rumi 1447 H — Presentasi Penilaian

Presentasi sinematik (HTML tunggal, offline) untuk Musyawarah Anggota Salman MM Teknik Unsoed.
Musyang: **Rabu, 23 Desember 2026 · 19.30 WIB / 20.30 WITA**.

```
publik/index.html        → untuk link publik (Netlify / VPS): trailer → countdown → "Segera bergabung ke Google Meet"
                           TIDAK berisi data penilaian.
dpo/Musyang-ArRumi.html  → khusus DPO (hasil build, TIDAK di-commit): trailer → countdown → PIN → penilaian → outro
src/                     → sumber: template.html, build.py, build_data.py, data.json, tes otomatis
CHECKPOINT.md            → konteks lengkap proyek & semua keputusan (baca ini dulu saat melanjutkan)
```

## Setup di VPS

```bash
git clone https://github.com/Jabalhatma24/musyang-arrumi.git
cd musyang-arrumi/src
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m playwright install --with-deps chromium     # hanya untuk tes otomatis
sudo apt install -y ffmpeg                            # dipakai build.py untuk foto trailer
```

## Build

PIN **tidak** disimpan di repo. Buat sendiri di VPS:

```bash
cd src
read -s -p "PIN 6 digit: " P && echo "$P" > .pin && chmod 600 .pin && unset P
MUSYANG_PIN=$(cat .pin) python build.py
```

Hasil: `dpo/Musyang-ArRumi.html` dan `publik/index.html`.

## Tes otomatis (Chromium headless)

```bash
cd src
python reg.py         # 16 panggung + cek kartu terpotong
python jit2.py        # angka acak tidak bergeser
python audit2.py      # audit per-frame: elemen nyasar / logo gepeng / kartu bocor
python gate_test.py   # trailer → countdown → PIN → lockout   (±4 menit)
python outro_pub.py   # outro + versi publik
# pakai Chrome tertentu: CHROME=/usr/bin/google-chrome python reg.py
```

## Deploy versi publik

Lihat `publik/CARA-UNGGAH.txt` (Netlify drag & drop, atau nginx di VPS).

## Data sumber (tidak di-commit karena berisi data pribadi pengurus)

- Spreadsheet nilai: Google Sheets `1soPCjovgn5QLUgpgwGjkqcay93nk7PMlJOn_lKMN8Mw` → `src/data.xlsx`
- Folder LPJ (Drive): `1qwpm7Jd7BXALPP8PEammPL8ceUc_9h07`
- `src/data.json` (hasil `build_data.py`) sudah di-commit, jadi build tidak butuh file sumber di atas.
  `build_data.py` hanya perlu dijalankan ulang jika nilai di spreadsheet berubah (butuh `data.xlsx` + `doc2.txt`).
