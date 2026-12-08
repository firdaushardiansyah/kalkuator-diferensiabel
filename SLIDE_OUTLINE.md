# Garis Besar Presentasi — Kalkulator Turunan & Diferensiabilitas (Kasus D)

## Slide 1 — Judul & Identitas
- **Judul**: Aplikasi Web Kalkulator Turunan & Diferensiabilitas Fungsi Aljabar
- **Konteks**: Quiz 3 Matematika Dasar (RL118) — Kasus D
- **Pengerjaan**: Individu (1 orang)

## Slide 2 — Tujuan & Latar Belakang Masalah
- Mahasiswa sering mengalami kesulitan tidak hanya saat menentukan hasil akhir turunan, tetapi juga saat:
  1. Memilih aturan turunan yang tepat (pangkat, hasil kali, atau hasil bagi) beserta syarat domainnya.
  2. Memahami perbedaan antara fungsi tidak kontinu, fungsi kontinu berpatahan, dan fungsi diferensiabel di titik sambung $x = a$.
- **Tujuan**: Membangun aplikasi web offline yang menghitung secara eksak (pecahan rasional), menampilkan langkah runtut, memvisualisasikan asimtot/lubang/patahan, dan memverifikasi hasil terhadap SymPy.

## Slide 3 — Landasan Rumus Matematika
1. **Aturan Pangkat**: $\frac{d}{dx}(x^n) = n \cdot x^{n-1}$ (serta $\frac{d}{dx}(c) = 0$).
2. **Aturan Hasil Kali**: $(uv)' = u'v + uv'$.
3. **Aturan Hasil Bagi**: $\left(\frac{u}{v}\right)' = \frac{u'v - uv'}{v^2}$, untuk $v(x) \neq 0$.
4. **Syarat Diferensiabel di $x = a$**:
   - Kontinu di $a$: $\lim_{x \to a^-} f(x) = \lim_{x \to a^+} f(x) = f(a)$.
   - Turunan kiri dan turunan kanan ada, bernilai hingga, dan sama: $f'_-(a) = f'_+(a)$.

## Slide 4 — Arsitektur & Cara Kerja Aplikasi
- **Pemisahan Modul**:
  - `core/parser.py`: Tokenizer + parser recursive-descent aman tanpa `eval`/`exec`/`sympify`.
  - `core/polynomial.py`: Representasi polinomial berbasis `fractions.Fraction` eksak, algoritma Euclid GCD atas $\mathbb{Q}[x]$, dan pencari akar eksak hingga derajat 2.
  - `core/derivative.py`: Klasifikasi AST -> pemilihan aturan otomatis -> langkah bernomor -> verifikasi numerik.
  - `core/piecewise.py`: Evaluasi $f(a)$, limit satu sisi, turunan satu sisi, tabel hasil bagi selisih.
  - `ui/`: Antarmuka bertema kertas ilmiah cokelat-putih solid serta grafik Matplotlib.
- **Alur Data**: Input teks $\rightarrow$ AST & Pratinjau LaTeX $\rightarrow$ Klasifikasi & Hitung Eksak $\rightarrow$ Langkah + Grafik + Verifikasi.

## Slide 5 — Fitur Aplikasi (Demo Singkat)
- **Tab Turunan**: Input langsung, tombol contoh cepat, pilihan aturan otomatis, deteksi asimtot vertikal (mis. `(x+1)/(x-2)`) dan lubang faktor persekutuan (mis. `(x^2-1)/(x-1)`).
- **Tab Diferensiabilitas**: Dua cabang polinomial ($x < a$ dan $x \ge a$), dukungan input pecahan ($a = 1/2$), tiga status kesimpulan (Diferensiabel, Patahan, Tidak Kontinu), grafik bulatan penuh/kosong + garis singgung satu sisi, dan tabel pendukung.
- **Tab Rumus & Cara Kerja**: Referensi rumus dan format masukan.
- **Penanganan Kesalahan**: Menolak masukan tidak valid dan penyebut nol dengan pesan jelas.

## Slide 6 — Hasil Pengujian & Verifikasi
- Seluruh 11 kasus uji utama diverifikasi secara manual, lewat `pytest`, dan dicek silang secara simbolik terhadap SymPy (`sympy.diff` dan `sympy.limit`).
- Seluruh input tidak valid (kurung tidak seimbang, penyebut nol, karakter ilegal, bentuk ambigu `x+1/x-2`, hingga percobaan injeksi kode `__import__('os')`) tertangani aman tanpa crash.
- Penutup: Aplikasi siap dijalankan secara lokal dan offline untuk membantu pembelajaran turunan dan diferensiabilitas.
