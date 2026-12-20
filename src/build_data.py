"""Build data.json for the Musyang presentation from the source files.
Percentages are read from the spreadsheet cells (row numbers), never typed by hand."""
import json, re, openpyxl

wb = openpyxl.load_workbook('data.xlsx', data_only=True)
pp = wb['Penilaian program']
ik = wb['Indikator Penilaian']

def F(r):  # persentase ketercapaian proker (row r)
    return round(float(pp[f'F{r}'].value) * 100, 2)

def G(r):  # persentase bidang/biro
    return round(float(pp[f'G{r}'].value) * 100, 2)

def N(r):  # nama proker di sheet
    return str(pp[f'C{r}'].value).strip()

# ---- people from LPJ Sekum Lampiran 2 (prodi, angkatan, jabatan) ----
people = {}
for line in open('doc2.txt', encoding='utf-8'):
    m = re.match(r'^\d+ \| \d+ \| (.+?) \| [^|]* \| (H1[A-H]\d{6}) \| (.+?) \| (.+?) \| (\d{4}) \|', line)
    if m:
        name, nim, jab, prodi, ang = m.groups()
        people[name.strip()] = dict(nama=name.strip(), jabatan=jab.strip(), prodi=prodi.strip(), angkatan=ang)
assert len(people) == 46, len(people)
people.pop('Nazmi Neza Arifaktara')  # keputusan user: tidak ditampilkan

def P(name):
    return dict(people[name])

def item(r, label=None):
    return dict(nama=label or N(r), persen=F(r), capai=pp[f'D{r}'].value, target=pp[f'E{r}'].value)

def proker(nama, rows, pj=None, labels=None):
    subs = [item(r, (labels or {}).get(r)) for r in rows]
    return dict(nama=nama, items=subs, pj=pj or [])

stages = []

def stage(sid, judul, sub, jenis, nilai_row, prokers, pimpinan, staf, warna):
    stages.append(dict(id=sid, judul=judul, sub=sub, jenis=jenis, persen=G(nilai_row),
                       prokers=prokers, pimpinan=pimpinan, staf=staf, warna=warna))

def card(name, prokers_pj, gold=False, membawahi=None):
    c = P(name)
    c['prokers'] = prokers_pj
    c['gold'] = gold
    if membawahi is not None:
        c['membawahi'] = membawahi
    return c

def mk(sid, judul, sub, jenis, nilai_row, prokers, lead, warna):
    """lead = name of pimpinan; staff derived from PJ lists in order of SK."""
    order = [n for n in people if n in {p for pk in prokers for p in pk['pj']} | {lead}]
    by = lambda n: [pk for pk in prokers if n in pk['pj']]
    lead_card = card(lead, by(lead), gold=True, membawahi=[pk['nama'] for pk in prokers])
    staff = [card(n, by(n)) for n in order if n != lead]
    stage(sid, judul, sub, jenis, nilai_row, prokers, lead_card, staff, warna)

# ---- BPH ----
ketum = [proker('Syuro Pleno', [4], ['Izzat Al Haq'])]
stage('ketum', 'Ketua Umum', 'Badan Pengurus Harian', 'solo', 4, ketum,
      card('Izzat Al Haq', ketum, gold=True), [], 'gold')
waketum = [proker('Salman Award', [5], ['Andrian Ammar Maulana']),
           proker('Salman Sport', [6], ['Andrian Ammar Maulana'])]
stage('waketum', 'Wakil Ketua Umum', 'Badan Pengurus Harian', 'solo', 5, waketum,
      card('Andrian Ammar Maulana', waketum, gold=True), [], 'gold')
mk('sekum', 'Sekretaris Umum', 'Badan Pengurus Harian', 'tim', 7, [
    proker('Backup Berkas Kesekretariatan', [7], ['Zahratul Askia']),
    proker('Administrasi Rutin', [8], ['Zahratul Askia']),
    proker('Pendataan & Pengadaan Inventaris', [9], ['Averell Luthfan Rabbaniansyah']),
    proker('Piket Kesekretariatan', [10], ['Ramadhani Abdillah Basyir']),
    proker('Sertifikat Kepengurusan', [11], ['Averell Luthfan Rabbaniansyah']),
    proker('Database Salman', [12], ['Ramadhani Abdillah Basyir']),
], 'Zahratul Askia', 'teal')
mk('bendum', 'Bendahara Umum', 'Badan Pengurus Harian', 'tim', 13, [
    proker('Pembukuan Keuangan', [13], ['Kaira Meilasya Nayada']),
    proker('IWP (Iuran Wajib Pengurus)', [14], ["Difa' Tamaya Maulidina Adz Dzikro"]),
    proker('ISA (Iuran Sukarela Anggota)', [15], ["Difa' Tamaya Maulidina Adz Dzikro"]),
    proker('Transparansi IWP & ISA', [16], ["Difa' Tamaya Maulidina Adz Dzikro"]),
    proker('Buku Bendahara', [17], ['Muhammad Fikri Adiza']),
], 'Kaira Meilasya Nayada', 'amber')
mk('kaderisasi', 'Kaderisasi', 'Bidang', 'tim', 18, [
    proker('Database', [18], ['Pandu Wira Yudha']),
    proker('Amal Yaumi', [19], ['Azka Azkiya Elhaq']),
    proker('KOMDIS', [20], ['Isnanisa Rasyidah']),
    proker('Tahsin – Tahfidz', [21], ['Abisyena Janitra Mahendra Priyambudi']),
    proker('Training Anggota 1', [22], ['Muhammad Zidane Abdurrahman', 'Yosi Rahmawati']),
    proker('Support System + Rihlah', [24, 23], ['Syefen Two Daffa']),
], 'Azka Azkiya Elhaq', 'violet')
mk('syiar', 'Syiar', 'Bidang', 'tim', 25, [
    proker('Ramadhan Far From Home', [25, 26, 27, 28, 29, 30], ['Fawwaz Agha Listyawan'],
           {25: 'ODOJ', 26: 'Tadarus', 27: 'Kajian Akhir Pekan', 28: 'Salman Berbagi', 29: 'Konten Religi', 30: 'Halal bi Halal'}),
    proker('Salman Mensyiarkan', [31, 32, 33, 34], ['Faried Mahfuds']),
    proker('Kajian Akbar (KABAR)', [35], ['Fikri Nur Ramadhan']),
], 'Rinaldi Dasa Bahtiar', 'emerald')
mk('humas', 'Humas', 'Bidang', 'tim', 36, [
    proker('SUBASA', [36], ['Revalina Az-Zahra Zulfikar', 'Zahwa Nafiza Azzahra']),
    proker('Salman Open House', [37], ['Rasydan Ghifari Lukito']),
], 'Riyan', 'sky')
mk('kemuslimahan', 'Kemuslimahan', 'Bidang', 'tim', 38, [
    proker('Seminar Kemuslimahan', [38], ['Wati Rustati']),
    proker('Great Muslimah Training', [39], []),   # PJ (Nazmi) tidak ditampilkan
    proker('DORAEMON', [40], ['Tiara Puspita Devi']),
    proker('Muslimah Care', [41], ['Adjeng Mutiara Dewi']),
], 'Adjeng Mutiara Dewi', 'rose')
mk('se', 'Syariah Entrepreneur', 'Bidang', 'tim', 42, [
    proker('Dagangan Salman (GANGSAL)', [42], ["Muhammad Dhiya Ul'haq"]),
    proker('Identitas Salman', [43], ['Aufa Taufik Sawaludin']),
], 'Alwan Julianto', 'orange')
mk('dkm', 'Dewan Kemakmuran Masjid', 'Biro', 'tim', 44, [
    proker('Kajian Rutin', [44], ['Mohammad Zulfan Ramadhan']),
    proker('Jumat Berkah', [45], ['Javier Anthonio Justiansah']),
    proker('Cinta Masjid', [46], ['Mudzaky Achmad Mirza']),
    proker('Inventaris Masjid', [47], ['Muhammad Ryan Muchlisin']),
], 'Rifky Dwi Rahmat Prakoso', 'lime')
mk('media', 'Media', 'Bidang', 'tim', 48, [
    proker('Nurani X Sains', [48], ['Labibul Falah Mahmud', 'Khoerul Fahmi Sulistya']),
    proker('Salman TikTok', [49], ['Arifin Budi Kusuma']),
    proker('Salman Vision X Salman Talk', [50], ['Amar Yasir Wahid Suwarno']),
], 'Muhammad Qamarun Hatma', 'fuchsia')
mk('mentoring', 'Mentoring', 'Biro', 'tim', 51, [
    proker('Grand Opening Mentoring', [51], ['Hafizh Abyan Hawali']),
    proker('Sekolah & Forum Mentor (SERUM)', [52, 53], ['Fauzan Abdillah', 'Imtiyaza Nissa'],
           {52: 'Indikator 1', 53: 'Indikator 2'}),
    proker('Mentoring Reguler', [54], ['Safina Nabilatuz Zulfa', 'Muhammad Adhitya Restu Fadillah']),
], 'Hammed Jastiko Apuranam', 'cyan')

kabinet = dict(
    nama='Kabinet Ar-Rumi', periode='1447 H',
    indikator=[
        dict(nama='Program Kerja', desc='Program dan target kerja terlaksana minimal 75%', bobot=50,
             nilai=float(ik['G5'].value), komponen=[dict(nama='Penilaian program kerja', bobot=50, nilai=float(ik['G4'].value))]),
        dict(nama='Manajemen Organisasi', desc='Sistem serta fungsi manajemen organisasi terlaksana dengan baik', bobot=25,
             nilai=float(ik['G9'].value), komponen=[dict(nama='TA 1', bobot=12.5, nilai=float(ik['G7'].value)),
                                                     dict(nama='Profesionalitas', bobot=12.5, nilai=float(ik['G8'].value))]),
        dict(nama='Kaderisasi', desc='Adanya kaderisasi yang berkesinambungan', bobot=25,
             nilai=float(ik['G13'].value), komponen=[dict(nama='TA 2', bobot=12.5, nilai=float(ik['G11'].value)),
                                                      dict(nama='Komdis + Menpeng', bobot=12.5, nilai=float(ik['G12'].value))]),
    ],
    total=float(ik['G15'].value), kategori=str(ik['G17'].value).strip().title(),
)

# ---- verification ----
names = [c['nama'] for s in stages for c in [s['pimpinan']] + s['staf']]
assert len(names) == len(set(names)) == 45, (len(names), len(set(names)))
assert set(names) == set(people), set(people) ^ set(names)
rows = sorted(r for s in stages for pk in s['prokers'] for r in [0] for _ in pk['items'])
n_items = sum(len(pk['items']) for s in stages for pk in s['prokers'])
assert n_items == 51, n_items
for s in stages:
    for c in s['staf']:
        assert c['prokers'], ('staf tanpa proker', c['nama'])
assert abs(sum(i['nilai'] for i in kabinet['indikator']) - kabinet['total']) < 0.051

json.dump(dict(stages=stages, kabinet=kabinet), open('data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for s in stages:
    print(f"{s['id']:13} {s['persen']:6.2f}%  lead={s['pimpinan']['nama']:28} staf={len(s['staf'])} prokers={len(s['prokers'])}")
print('kabinet', kabinet['total'], kabinet['kategori'], [i['nilai'] for i in kabinet['indikator']])
