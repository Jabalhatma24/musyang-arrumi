"""Build 2 versi:
   dpo/    → Musyang-ArRumi.html  (trailer → countdown → PIN → penilaian → outro) — data terenkripsi PIN
   publik/ → index.html           (trailer → countdown → "segera join gmeet")    — TANPA data penilaian
"""
import base64, json, pathlib, os, sys, subprocess, tempfile, shutil
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

B = pathlib.Path(__file__).parent
ROOT = pathlib.Path(__file__).resolve().parent.parent
DPO, PUB = ROOT / 'dpo', ROOT / 'publik'
for d in (DPO, PUB): d.mkdir(parents=True, exist_ok=True)
(DPO / 'foto').mkdir(exist_ok=True); (DPO / 'momen').mkdir(exist_ok=True)

PIN = os.environ.get('MUSYANG_PIN') or sys.exit('set MUSYANG_PIN')
assert PIN.isdigit() and len(PIN) == 6
b64 = lambda x: base64.b64encode(x).decode()

# ---------- shared assets ----------
fonts = []
for fam, files in (('Mont', 'montserrat'), ('Int', 'inter'), ('Osw', 'oswald')):
    for f in sorted((B / 'fonts').glob(f'{files}_*.woff2')):
        w = f.stem.split('latin-')[1].split('-')[0]
        fonts.append(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;font-display:block;src:url(data:font/woff2;base64,{b64(f.read_bytes())}) format('woff2')}}")
logo = 'data:image/png;base64,' + b64((B / 'logo-salman.png').read_bytes())
REEL_SRC = [
 ("cand/pleno_1.jpg", "MARET", "Syuro Pleno", "MAR"),
 ("cand/rffh_1.jpg", "RAMADHAN", "Ramadhan Far From Home", "MAR"),
 ("cand/kajian_1.jpg", "APRIL", "Kajian Rutin", "APR"),
 ("cand/award_0.jpg", "MEI", "Salman Sport", "MEI"),
 ("cand/doraemon_1.jpg", "MEI", "DORAEMON", "MEI"),
 ("cand/subasa_0.jpg", "MEI", "Studi Banding Salman", "MEI"),
 ("cand/sigma_0.jpg", "JUNI", "SIGMA X Salman Talk", "JUN"),
 ("cand/kemus_2.jpg", "SEPTEMBER", "Seminar Kemuslimahan", "SEP"),
 ("cand/soh_2.jpg", "SEPTEMBER", "Salman Open House", "SEP"),
 ("cand/gom_0.jpg", "SEPTEMBER", "Grand Opening Mentoring", "SEP"),
 ("cand/ta1_1.jpg", "OKTOBER", "Training Anggota 1", "OKT"),
 ("cand/serum_1.jpg", "NOVEMBER", "Sekolah & Forum Mentor", "NOV"),
 ("cand/kemus_0.jpg", "NOVEMBER", "Great Muslimah Training", "NOV"),
 ("cand/gangsal_0.jpg", "SEPANJANG PERIODE", "Dagangan Salman", "NOV"),
]
reel = []
for src, bulan, keg, m in REEL_SRC:
    tmp = tempfile.mktemp(suffix='.jpg')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(B / src), '-vf',
                    'scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720', '-q:v', '6', tmp], check=True)
    reel.append({'src': 'data:image/jpeg;base64,' + b64(open(tmp, 'rb').read()), 'bulan': bulan, 'kegiatan': keg, 'm': m})
    os.remove(tmp)

tpl = (B / 'template.html').read_text()
tpl = tpl.replace('/*__FONTS__*/', '\n'.join(fonts)).replace('/*__LOGO__*/', logo).replace('/*__REEL__*/[]', json.dumps(reel))

# ---------- data (DPO only) ----------
data = json.loads((B / 'data.json').read_text())
for s in data['stages']:                       # nilai per proker TIDAK ikut
    for c in [s['pimpinan'], *s['staf']]:
        c['prokers'] = [{'nama': pk['nama']} for pk in c['prokers']]
    for pk in s['prokers']:
        for it in pk['items']:
            for k in ('persen', 'capai', 'target'): it.pop(k, None)
data['kabinet']['pembina'] = 'Pak Yusuf'
ITER = 600_000
salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(PIN.encode())
ct = AESGCM(key).encrypt(iv, json.dumps(data, ensure_ascii=False).encode(), None)
enc = json.dumps({'salt': b64(salt), 'iv': b64(iv), 'iter': ITER, 'ct': b64(ct)})

dpo = tpl.replace('/*__ENC__*/null', enc).replace('/*__PUBLIC__*/false', 'false')
pub = tpl.replace('/*__ENC__*/null', 'null').replace('/*__PUBLIC__*/false', 'true')
for h in (dpo, pub):
    assert not any(t in h for t in ('__ENC__', '__LOGO__', '__FONTS__', '__REEL__', '__PUBLIC__'))
(DPO / 'Musyang-ArRumi.html').write_text(dpo, encoding='utf-8')
(PUB / 'index.html').write_text(pub, encoding='utf-8')

# ---------- helper files ----------
names = [p['nama'] for s in data['stages'] for p in [s['pimpinan'], *s['staf']]]
(DPO / 'foto' / 'DAFTAR-NAMA-FILE-FOTO.txt').write_text(
    'Simpan foto di folder ini dengan nama file PERSIS seperti di bawah (format .jpg / .jpeg / .png / .webp).\n'
    'Foto yang tidak ada otomatis memakai avatar inisial.\n\n' + '\n'.join(f'{n}.jpg' for n in names) + '\n', encoding='utf-8')
(DPO / 'momen' / 'BACA-FORMAT.txt').write_text(
    'FOTO MOMEN UNTUK OUTRO "MEMORIES 1447 H"\n'
    '=======================================\n'
    '- Beri nama file dengan nomor 2 digit: 01.jpg, 02.jpg, 03.jpg ... sampai 40 (disarankan ±20 foto).\n'
    '- Format: .jpg / .jpeg / .png / .webp   (contoh: 01.jpg, 02.png, 03.jpeg)\n'
    '- Diputar berurutan sesuai nomor, lalu berulang terus sampai Spasi / Esc ditekan.\n'
    '- Nomor yang kosong otomatis dilewati.\n'
    '- Paling bagus foto LANDSCAPE (16:9). Foto portrait tetap tampil utuh dengan latar blur.\n'
    '- Ukuran ideal ±1600 px sisi panjang, < 1 MB per foto (supaya lancar).\n'
    '- Jika folder ini kosong, outro memakai foto dokumentasi dari LPJ sebagai sementara.\n', encoding='utf-8')
for n in ('BACA-DULU.txt',):
    if (ROOT / n).exists(): shutil.move(str(ROOT / n), str(DPO / n))
for old in ('Musyang-ArRumi.html',):
    if (ROOT / old).exists(): (ROOT / old).unlink()
if (ROOT / 'foto').exists() and not any(p for p in (ROOT / 'foto').iterdir() if p.name != 'DAFTAR-NAMA-FILE-FOTO.txt'):
    shutil.rmtree(ROOT / 'foto')
print('dpo   ', DPO / 'Musyang-ArRumi.html', round(len(dpo) / 1024), 'KB')
print('publik', PUB / 'index.html', round(len(pub) / 1024), 'KB')
