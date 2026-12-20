# CHECKPOINT — Presentasi Musyang Kabinet Ar-Rumi 1447 H (Salman MM Teknik Unsoed)

User = DPO (Dewan Pengawas Organisasi), bahasa Indonesia. Musyang: **Rabu 23 Des 2026 19.30 WIB / 20.30 WITA**, via Google Meet.
Mau tampilan sinematik, BUKAN PPT, tanpa bug. Selalu paparkan rencana dulu, lalu eksekusi + uji otomatis.

## Repo
GitHub (private): https://github.com/Jabalhatma24/musyang-arrumi — semua path di bawah relatif ke root repo.

## Struktur
- `src/template.html` — semua HTML/CSS/JS (gate trailer/countdown/PIN, panggung, finale, penutup, outro)
- `src/build.py` — build 2 versi → `dpo/Musyang-ArRumi.html` (terenkripsi PIN) & `publik/index.html` (tanpa data)
  - Build: `cd src && MUSYANG_PIN=$(cat .pin) python3 build.py`  (butuh ffmpeg, cryptography)
  - `.pin` TIDAK di-commit → buat sendiri (lihat README)
- `src/build_data.py` — spreadsheet → `src/data.json` (butuh `data.xlsx` + `doc2.txt`, tidak di-commit; data.json sudah di-commit)
- `src/cand/` — 14 foto trailer (dipakai build.py), `src/fonts/`, `src/logo-salman.png`
- Tes (Chromium headless, `CHROME=/path` opsional): `reg.py` (16 panggung + kartu), `jit2.py` (angka tidak bergeser),
  `audit2.py` (audit per frame CORNER/SQUASH/LEAK), `gate_test.py` (trailer/countdown/PIN/lockout, ±4 mnt), `outro_pub.py`
- `dpo/` — `BACA-DULU.txt`, `foto/` (foto pengurus: nama file = nama orang), `momen/` (01.jpg…40 untuk outro). JANGAN diunggah publik.
- `publik/` — `index.html` + `CARA-UNGGAH.txt` (Netlify drop / nginx VPS)

## Sumber data
- Spreadsheet: https://docs.google.com/spreadsheets/d/1soPCjovgn5QLUgpgwGjkqcay93nk7PMlJOn_lKMN8Mw (export xlsx)
- Folder LPJ Drive: https://drive.google.com/drive/folders/1qwpm7Jd7BXALPP8PEammPL8ceUc_9h07
- Nilai bidang = kolom "Persentase Bidang/Biro" (G). Kabinet 76,3 (Baik): 49 + 19,6 + 7,7.
- 45 pengurus (Nazmi Neza Arifaktara DIKELUARKAN; GMT tampil tanpa PJ). Pembina: Pak Yusuf. DPO tanpa nama.

## Keputusan user
- Kartu FIFA pengurus (foto, nama, jabatan, prodi, angkatan, proker) → kadiv/Sekum/Bendum kartu emas terakhir → formasi → drumroll % bidang.
- Ketum & Waketum kartu solo; Sekum & Bendum tim + staf.
- Nilai per proker DISAMARKAN (angka acak buram + bar naik-turun), nilai per proker dihapus dari file.
- Tanpa stat jumlah kepanitiaan. Urutan panggung bisa diubah (menu M, localStorage).
- Trailer 45 dtk: kalimat + 2 quote (TANPA sumber) + reel 14 foto LPJ dgn lini masa bulan. Tanpa angka statistik.
- Countdown ke 23 Des 19.30 WIB → DPO: PIN 6 digit (AES-256-GCM, PBKDF2 600k; 5x salah = lock 30 dtk; Ctrl+Shift+K pintas ke PIN; Esc skip trailer; sessionStorage "ingat").
  Publik: "Segera bergabung ke Google Meet Musyang yang telah disediakan" (teks saja, tanpa tombol).
- Outro "THE END / MEMORIES 1447 H" + kredit bergulir (Pembina, DPO, semua pengurus), loop sampai Spasi/Esc.
- Angka dalam slot lebar tetap (`slots()`), tanpa jitter.
- File DPO jangan dipublikasikan (PIN 6 digit bisa di-brute-force offline).

## Status uji terakhir (v5): semua lulus
Audit frame 0 CORNER/SQUASH, 0 error JS, publik tanpa data. Catatan: mundur (←) membalik kartu yang sudah dibuka dalam 0,3 dtk (bukan bocor).

## Pending
- User bilang "masih ada yang perlu dibenahi" → TANYAKAN dulu apa saja.
- Menunggu dari user: logo kabinet (`dpo/logo-kabinet.png`), foto pengurus (`dpo/foto/`), foto momen (`dpo/momen/01.jpg…`), PIN final (PIN lama sudah terekspos di chat → wajib ganti).
