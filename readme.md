# Eksperimen SML - Phishing Email Detection

Repository ini dibuat untuk memenuhi **Kriteria 1 Submission Membangun Sistem Machine Learning**, yaitu melakukan eksperimen terhadap dataset pelatihan, membuat otomatisasi preprocessing, dan menambahkan workflow GitHub Actions agar preprocessing dapat berjalan otomatis setiap trigger.

Dataset yang digunakan adalah **Phishing Email Detection 2026 Dataset** dengan skema fitur seperti:
- `emailid`
- `senderemail`
- `subject`
- `haslink`
- `hasattachment`
- `urgencyscore`
- `spellingerrors`
- `emaillengthwords`
- `isphishing`

## Struktur Repository

```text
Eksperimen_SML_Nama-siswa/
├── .github/
│   └── workflows/
│       └── preprocessing.yml
├── phishing_email_raw/
│   └── phishing_email_detection_2026_dataset.csv
├── preprocessing/
│   ├── Eksperimen_Nama-siswa.ipynb
│   ├── automate_Nama-siswa.py
│   ├── requirements.txt
│   ├── src/
│   │   └── preprocessing_utils.py
│   └── phishing_email_preprocessing/
│       ├── phishing_email_processed.csv
│       ├── train.csv
│       ├── test.csv
│       ├── encoders.json
│       └── preprocessing_metadata.json
└── README.md
```

## Tujuan Repository

Repository ini mencakup tiga bagian utama:
1. **Eksperimen manual** pada notebook untuk data loading, EDA, dan preprocessing.
2. **Automasi preprocessing** melalui file Python agar proses yang sama dapat dijalankan ulang secara konsisten.
3. **Workflow GitHub Actions** untuk menjalankan preprocessing secara otomatis dan menghasilkan dataset terbaru.

## Tahapan Preprocessing

Tahapan preprocessing yang diimplementasikan pada file `automate_Nama-siswa.py` dan `src/preprocessing_utils.py` meliputi:
- Membaca dataset mentah.
- Validasi nama kolom wajib.
- Standardisasi nama kolom.
- Ekstraksi domain dari `senderemail`.
- Pembersihan teks pada kolom `subject`.
- Pembuatan fitur turunan dari subject, seperti panjang teks, jumlah kata, dan keyword phishing.
- Pembuatan fitur tambahan seperti:
  - `is_short_email`
  - `is_high_urgency`
  - `has_many_typos`
  - `domain_freq`
  - `subject_freq`
- Encoding fitur kategorikal.
- Penghapusan kolom yang tidak dipakai untuk training.
- Split data menjadi `train.csv` dan `test.csv`.
- Penyimpanan metadata preprocessing dan mapping encoder.

## Menjalankan Preprocessing Secara Lokal

Masuk ke folder repository, lalu jalankan:

```bash
pip install -r preprocessing/requirements.txt
python preprocessing/automation.py
```

Output preprocessing akan tersimpan di folder:

```text
preprocessing/phishing_email_preprocessing/
```

## Workflow GitHub Actions

Workflow GitHub Actions berada pada file:

```text
.github/workflows/preprocessing.yml
```

Workflow ini akan:
- Checkout repository.
- Install dependency Python.
- Menjalankan script preprocessing.
- Mengunggah hasil preprocessing sebagai artifact.
- Commit hasil preprocessing terbaru ke repository.

Trigger workflow:
- `push`
- `pull_request`
- `workflow_dispatch`

## Output Preprocessing

Folder output preprocessing berisi:
- `phishing_email_processed.csv` → dataset hasil preprocessing penuh
- `train.csv` → data train
- `test.csv` → data test
- `encoders.json` → mapping encoding fitur kategorikal
- `preprocessing_metadata.json` → informasi bentuk data dan kolom hasil preprocessing
