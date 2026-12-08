# Kalkulator Turunan & Diferensiabilitas (Quiz 3 Matematika Dasar RL118, Kasus D)

Aplikasi web interaktif berbasis Python dan Streamlit untuk menghitung turunan pertama fungsi aljabar secara eksak beserta langkah-langkahnya, serta memeriksa kontinuitas dan diferensiabilitas fungsi potongan di titik sambung $x = a$.

## Daftar Fitur Utama

1. **Masukan Fungsi Langsung & Pratinjau LaTeX**
   Pengguna mengetik $f(x)$ langsung pada formulir. Aplikasi mem-parsing masukan dan menampilkan pratinjau fungsi yang terbaca dalam notasi LaTeX.
2. **Pemilihan Aturan Turunan Otomatis**
   Aplikasi mengklasifikasikan bentuk fungsi dari Abstract Syntax Tree (AST) dan memilih aturan yang sesuai:
   - **Aturan Pangkat**: polinomial tunggal (derajat maksimal 6) dan konstanta.
   - **Aturan Hasil Kali**: perkalian dua faktor polinomial non-konstan (masing-masing berderajat $\le 2$, faktor konstanta diserap ke salah satu faktor).
   - **Aturan Hasil Bagi**: pembagian dua polinomial $u(x)/v(x)$ (masing-masing berderajat $\le 2$, dengan syarat $v(x) \neq 0$).
3. **Langkah Penyelesaian Runtut & Eksak**
   Seluruh perhitungan koefisien dan nilai titik menggunakan tipe pecahan eksak (`fractions.Fraction`), bukan pendekatan floating-point. Langkah ditampilkan bernomor layaknya lembar kerja matematika dengan render LaTeX.
4. **Penanganan Domain, Asimtot, dan Lubang**
   Menolak penyebut bernilai nol, mencari akar penyebut secara eksak (rasional maupun bentuk akar $\sqrt{m}$), serta mendeteksi faktor persekutuan antara pembilang dan penyebut (menampilkan bentuk sederhana sekaligus catatan lubang pada grafik).
5. **Pemeriksaan Diferensiabilitas Fungsi Potongan**
   Menganalisis fungsi dua cabang polinomial ($f_1(x)$ untuk $x < a$ dan $f_2(x)$ untuk $x \ge a$, masing-masing berderajat $\le 2$) dengan nilai $a$ yang dapat diubah (bulat, desimal, atau pecahan seperti `1/2`). Menampilkan $f(a)$, limit kiri, limit kanan, status kontinuitas, turunan kiri, turunan kanan, kesimpulan beserta alasan, serta tabel hasil bagi selisih dan nilai sekitar $a$.
6. **Grafik & Verifikasi Numerik Otomatis**
   Menampilkan grafik Matplotlib $f(x)$ dan $f'(x)$ (termasuk asimtot vertikal putus-putus dan penanda lubang), grafik dua cabang potongan dengan bulatan penuh/kosong serta garis singgung satu sisi, dan tabel verifikasi numerik hasil bagi selisih.
7. **Keamanan Parser**
   Menggunakan tokenizer dan recursive-descent parser buatan sendiri tanpa `eval`, `exec`, `sympify`, ataupun `parse_expr` pada masukan pengguna.

## Format Input yang Didukung

- **Bilangan**: bilangan bulat (`4`, `-2`), desimal bertitik (`0.5`, `1.25`), dan pecahan (`1/2`, `-3/4`). Gunakan titik `.` untuk desimal, bukan koma `,`.
- **Variabel**: hanya huruf kecil `x`.
- **Operator**: `+`, `-`, `*`, `/`, `^` atau `**`, serta tanda kurung `(` `)`.
- **Perkalian Implisit**: `2x`, `3(x+1)`, `x(x+1)`, `(2x+1)(x-3)`.
- **Aturan Kurung pada Pembagian**: tuliskan pembagian dua polinomial menggunakan tanda kurung pada pembilang dan penyebut, misalnya `(x+1)/(x-2)` atau `(x^2+1)/(x+3)`. Penulisan ambigu seperti `x+1/x-2` atau `1/2x` ditolak dengan petunjuk perbaikan.

## Cara Instalasi dan Menjalankan Secara Lokal (Offline)

1. Pastikan Python 3.10 atau lebih baru sudah terpasang.
2. Instal dependensi yang diperlukan:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run app.py
   ```
4. Buka alamat lokal yang muncul di terminal (umumnya `http://localhost:8501`) di browser.

## Menjalankan Pengujian Otomatis

```bash
pytest -v
```
