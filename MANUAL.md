# Manual Pengguna & Laporan Kasus Uji — Kalkulator Turunan & Diferensiabilitas

## 1. Petunjuk Penggunaan

### A. Tab "Turunan"
1. Buka aplikasi di browser (`streamlit run app.py`).
2. Ketik fungsi aljabar $f(x)$ pada kolom **"Masukkan fungsi f(x)"** (atau klik salah satu tombol **Contoh Cepat** untuk mengisi otomatis dan langsung menghitung).
   - Mendukung polinomial tunggal hingga derajat 6 (contoh: `4x^2 + 3x - 2`, `5`, `(x+1)^2`).
   - Mendukung perkalian dua faktor polinomial non-konstan berderajat $\le 2$ (contoh: `(2x+1)(x-3)`, `x(x+1)`, `3(x+1)(x-2)`).
   - Mendukung pembagian dua polinomial berderajat $\le 2$ (contoh: `(x+1)/(x-2)`, `(x^2-1)/(x-1)`).
3. Tekan **Enter** atau klik tombol **Hitung Turunan**.
4. Aplikasi menampilkan:
   - Pratinjau fungsi $f(x)$ yang terbaca parser dalam notasi LaTeX.
   - Aturan turunan yang dipilih otomatis (`Aturan Pangkat`, `Aturan Hasil Kali`, atau `Aturan Hasil Bagi`).
   - Langkah penyelesaian bernomor dari Langkah 1 hingga hasil akhir.
   - Kotak hasil akhir beserta catatan domain ($v(x) \neq 0$, akar penyebut, atau lubang jika ada faktor persekutuan).
   - Grafik $f(x)$ dan $f'(x)$ (garis putus-putus untuk asimtot vertikal dan bulatan kosong untuk lubang).
   - Tabel verifikasi numerik otomatis dengan hasil bagi selisih pusat ($h = 10^{-5}$).

### B. Tab "Diferensiabilitas"
1. Isi cabang kiri $f_1(x)$ untuk $x < a$, cabang kanan $f_2(x)$ untuk $x \ge a$ (masing-masing polinomial derajat $\le 2$), serta nilai titik sambung $a$ (mendukung bilangan bulat, desimal bertitik, dan pecahan seperti `1/2`).
2. Klik **Periksa Diferensiabilitas** (atau pilih salah satu tombol **Contoh Cepat Fungsi Potongan**).
3. Aplikasi menampilkan $f(a)$, limit kiri, limit kanan, status kontinuitas, turunan kiri, turunan kanan, langkah pemeriksaan runtut, kesimpulan beserta alasan eksplisit, grafik dua cabang (dengan bulatan penuh/kosong dan garis singgung satu sisi bila kontinu), tabel hasil bagi selisih untuk $h \in \{-0.1, -0.01, -0.001, 0.001, 0.01, 0.1\}$, serta tabel nilai sekitar $a$.

### C. Tab "Rumus & Cara Kerja"
Berisi ringkasan rumus aturan pangkat, aturan hasil kali, aturan hasil bagi, syarat diferensiabilitas di $x = a$, serta tabel format input yang diterima.

---

## 2. Daftar Fitur Wajib & Tambahan
- Input langsung $f(x)$ dengan pratinjau LaTeX dan form submit agar tidak menghitung ulang per ketukan.
- Pemilihan aturan turunan otomatis (Pangkat, Hasil Kali, Hasil Bagi) dengan perhitungan pecahan eksak (`fractions.Fraction`).
- Langkah penyelesaian bernomor dalam LaTeX.
- Pemeriksaan diferensiabilitas fungsi potongan ($x < a$ dan $x \ge a$) dengan nilai $a$ yang dapat diubah.
- Penanganan input tidak valid dan penyebut nol dengan pesan ramah berbahasa Indonesia (menggunakan parser recursive-descent sendiri tanpa `eval`, `exec`, `sympify`, atau `parse_expr`).
- Grafik Matplotlib, tabel hasil bagi selisih, verifikasi numerik, dan tombol salin LaTeX.

---

## 3. Perhitungan Manual & Tabel Perbandingan 11 Kasus Uji Wajib

Seluruh status di bawah ini diambil langsung dari eksekusi `pytest` (`tests/test_derivative.py`, `tests/test_piecewise.py`, `tests/test_sympy_crosscheck.py`, `tests/test_parser.py`, dan `tests/test_ui_apptest.py` — 74 tes lulus).

### Langkah Hitung Manual (Ringkas & Lengkap)
1. **Kasus 1** — $f(x) = 4x^2 + 3x - 2$:
   $\frac{d}{dx}(4x^2) = 4\cdot 2x^{1} = 8x$, $\frac{d}{dx}(3x) = 3\cdot 1x^{0} = 3$, $\frac{d}{dx}(-2) = 0$. Hasil: $f'(x) = 8x + 3$.
2. **Kasus 2** — $f(x) = (2x+1)(x-3)$:
   $u = 2x+1 \Rightarrow u' = 2$; $v = x-3 \Rightarrow v' = 1$.
   $f'(x) = u'v + uv' = 2(x-3) + (2x+1)(1) = 2x - 6 + 2x + 1 = 4x - 5$.
3. **Kasus 3** — $f(x) = \frac{x+1}{x-2}$:
   $u = x+1 \Rightarrow u'=1$; $v = x-2 \Rightarrow v'=1$, syarat $x-2 \neq 0 \Rightarrow x \neq 2$.
   $f'(x) = \frac{1(x-2) - (x+1)(1)}{(x-2)^2} = \frac{-3}{(x-2)^2}$, $x \neq 2$; $f$ dan $f'$ tak terdefinisi di $x = 2$.
4. **Kasus 4** — $f_1(x)=x^2$ ($x<1$), $f_2(x)=2x-1$ ($x\ge 1$), $a=1$:
   $f(1) = 2(1)-1 = 1$; $\lim_{x\to 1^-} f(x) = 1^2 = 1$; $\lim_{x\to 1^+} f(x) = 1 \Rightarrow$ kontinu.
   $f_1'(x) = 2x \Rightarrow f'_-(1)=2$; $f_2'(x)=2 \Rightarrow f'_+(1)=2$. Karena $2 = 2$, diferensiabel dengan $f'(1) = 2$.
5. **Kasus 5** — $f_1(x)=x^2$ ($x<1$), $f_2(x)=3x-2$ ($x\ge 1$), $a=1$:
   $f(1) = 3(1)-2 = 1$; $\lim_{x\to 1^-} f(x) = 1$; $\lim_{x\to 1^+} f(x) = 1 \Rightarrow$ kontinu.
   $f'_-(1) = 2(1) = 2$, sedangkan $f'_+(1) = 3$. Karena $2 \neq 3$, tidak diferensiabel (terdapat patahan di $x = 1$).
6. **Kasus 6** — $f_1(x)=3x-1$ ($x<0$), $f_2(x)=2x+1$ ($x\ge 0$), $a=0$:
   $f(0) = 2(0)+1 = 1$; $\lim_{x\to 0^-} f(x) = 3(0)-1 = -1$; $\lim_{x\to 0^+} f(x) = 1$.
   Karena $-1 \neq 1$, tidak kontinu di $x = 0 \Rightarrow$ turunan satu sisi tidak ada $\Rightarrow$ tidak diferensiabel.
7. **Kasus 7** — $f(x) = (x^2+1)(x^2-x)$:
   $u = x^2+1 \Rightarrow u'=2x$; $v = x^2-x \Rightarrow v'=2x-1$.
   $u'v = 2x(x^2-x) = 2x^3 - 2x^2$; $uv' = (x^2+1)(2x-1) = 2x^3 - x^2 + 2x - 1$.
   $f'(x) = 4x^3 - 3x^2 + 2x - 1$.
8. **Kasus 8** — $f(x) = \frac{x^2+1}{x+3}$:
   $u = x^2+1 \Rightarrow u'=2x$; $v = x+3 \Rightarrow v'=1$, $x \neq -3$.
   $u'v - uv' = 2x(x+3) - (x^2+1)(1) = 2x^2 + 6x - x^2 - 1 = x^2 + 6x - 1$.
   $f'(x) = \frac{x^2 + 6x - 1}{(x+3)^2}$, $x \neq -3$.
9. **Kasus 9** — $f(x) = \frac{x^2-1}{x-1}$:
   $u = x^2-1 \Rightarrow u'=2x$; $v = x-1 \Rightarrow v'=1$, $x \neq 1$.
   Aturan hasil bagi: $\frac{2x(x-1) - (x^2-1)}{(x-1)^2} = \frac{x^2 - 2x + 1}{(x-1)^2} = \frac{(x-1)^2}{(x-1)^2}$.
   Karena $u$ dan $v$ memiliki faktor persekutuan $(x-1)$, bentuk sederhana untuk $x \neq 1$ adalah $f(x) = x + 1$ dan $f'(x) = 1$, namun tetap ada lubang di $x = 1$.
10. **Kasus 10** — $f(x) = 5$:
    Turunan konstanta bernilai $0$, sehingga $f'(x) = 0$.
11. **Kasus 11** — $f_1(x)=x^2$ ($x<1/2$), $f_2(x)=x-1/4$ ($x\ge 1/2$), $a=1/2$:
    $f(1/2) = 1/2 - 1/4 = 1/4$; $\lim_{x\to (1/2)^-} f(x) = (1/2)^2 = 1/4$; $\lim_{x\to (1/2)^+} f(x) = 1/4 \Rightarrow$ kontinu.
    $f'_-(1/2) = 2(1/2) = 1$; $f'_+(1/2) = 1$. Sama-sama $1 \Rightarrow$ diferensiabel dengan $f'(1/2) = 1$.

### Tabel Perbandingan Hasil Uji

| No | Input | Hasil Manual | Hasil Aplikasi (Output Tes) | Status |
|---|---|---|---|---|
| 1 | `4x^2 + 3x - 2` | Aturan pangkat: $f'(x) = 8x + 3$ | `Aturan Pangkat`, `f'(x) = 8x + 3` | LULUS |
| 2 | `(2x+1)(x-3)` | Aturan hasil kali: $f'(x) = 4x - 5$ | `Aturan Hasil Kali`, `f'(x) = 4x - 5` | LULUS |
| 3 | `(x+1)/(x-2)` | Aturan hasil bagi: $f'(x) = \frac{-3}{(x-2)^2}$, $x \neq 2$ | `Aturan Hasil Bagi`, `f'(x) = -3/(x - 2)^2, x != 2`, catatan tak terdefinisi di $x = 2$ | LULUS |
| 4 | Potongan `x^2` ($x<1$), `2x - 1` ($x\ge 1$), $a=1$ | Kontinu ($1$), kiri $2$, kanan $2$ $\rightarrow$ Diferensiabel ($2$) | `Diferensiabel`, $f(1)=1$, limit kiri $=1$, limit kanan $=1$, kiri $=2$, kanan $=2$ | LULUS |
| 5 | Potongan `x^2` ($x<1$), `3x - 2` ($x\ge 1$), $a=1$ | Kontinu ($1$), kiri $2$, kanan $3$ $\rightarrow$ Tidak diferensiabel (patahan) | `Tidak Diferensiabel (Patahan)`, kontinu, kiri $=2$, kanan $=3$ | LULUS |
| 6 | Potongan `3x - 1` ($x<0$), `2x + 1` ($x\ge 0$), $a=0$ | Limit kiri $-1 \neq f(0)=1$ $\rightarrow$ Tidak kontinu, tidak diferensiabel | `Tidak Diferensiabel (Tidak Kontinu)`, `fa=1`, `left_limit=-1`, turunan satu sisi `None` | LULUS |
| 7 | `(x^2+1)(x^2-x)` | Aturan hasil kali: $f'(x) = 4x^3 - 3x^2 + 2x - 1$ | `Aturan Hasil Kali`, `f'(x) = 4x^3 - 3x^2 + 2x - 1` | LULUS |
| 8 | `(x^2+1)/(x+3)` | Aturan hasil bagi: $f'(x) = \frac{x^2+6x-1}{(x+3)^2}$, $x \neq -3$ | `Aturan Hasil Bagi`, `f'(x) = (x^2 + 6x - 1)/(x + 3)^2, x != -3` | LULUS |
| 9 | `(x^2-1)/(x-1)` | Hasil bagi + bentuk sederhana $1$ ($x \neq 1$), lubang di $x=1$ | `Aturan Hasil Bagi`, `has_common_factor=True`, bentuk sederhana `1`, `hole_roots=(1,)` | LULUS |
| 10 | `5` | Aturan pangkat (konstanta): $f'(x) = 0$ | `Aturan Pangkat`, `f'(x) = 0` | LULUS |
| 11 | Potongan `x^2` ($x<1/2$), `x - 1/4` ($x\ge 1/2$), $a=1/2$ | Kontinu ($1/4$), kiri $1$, kanan $1$ $\rightarrow$ Diferensiabel ($1$) | `Diferensiabel`, `a=1/2`, `fa=1/4`, `derivative_at_a=1` | LULUS |

### Ringkasan Uji Input Tidak Valid & Verifikasi SymPy
- **Input tidak valid**: string kosong, `(x+1`, `(x+1)/0`, `abc`, `x^3/(x^2)`, `x+1/x-2`, `__import__('os')`, `2x+*3`, `1,5x`, `1/2x`, serta nilai `a` kosong/non-angka seluruhnya ditolak dengan pesan jelas (`ParseError` / `MathDomainError`) tanpa crash atau traceback di UI (`test_parser.py` dan `test_ui_apptest.py` LULUS).
- **Verifikasi silang SymPy**: seluruh 15 ekspresi turunan dan 6 fungsi potongan di `tests/test_sympy_crosscheck.py` identik secara simbolik dengan `sympy.diff` dan `sympy.limit` (LULUS).

---

## 4. Pernyataan Penggunaan AI

Dalam pengerjaan tugas ini, perangkat kecerdasan buatan digunakan sebagai alat bantu teknis sebagai berikut:
- **Google Antigravity (Gemini 4 Hydrogen)**: membantu merancang arsitektur parser dan modul polinomial eksak, menulis dan men-debug kode aplikasi Streamlit serta suite pengujian `pytest`/`SymPy`, merancang tata letak UI cokelat-putih solid, dan menyusun draf dokumentasi serta skrip presentasi. Seluruh hasil perhitungan tetap diverifikasi secara manual dan otomatis melalui `pytest` serta perbandingan simbolik dengan `SymPy`.
