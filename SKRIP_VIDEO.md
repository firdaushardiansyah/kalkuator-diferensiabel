# Skrip Video Demo — Kalkulator Turunan & Diferensiabilitas (Durasi ≤ 7 Menit)

Total durasi target: **6 menit 30 detik**.

---

## 00:00 – 00:45 | Pembukaan & Pengenalan Aplikasi
- **Tampilan layar**: Halaman awal aplikasi di browser (`http://localhost:8501`), tab **Turunan** dalam keadaan siap.
- **Narasi**:
  > "Halo, saya akan mendemokan aplikasi web Kalkulator Turunan dan Diferensiabilitas untuk Quiz 3 Matematika Dasar RL118 Kasus D. Aplikasi ini dibangun dengan Python dan Streamlit menggunakan perhitungan pecahan eksak (`Fraction`), bukan pendekatan desimal mengambang, sehingga hasilnya selalu presisi. Di layar terlihat tiga tab utama: **Turunan**, **Diferensiabilitas**, dan **Rumus & Cara Kerja**."

## 00:45 – 01:35 | Penjelasan Singkat Rumus & Keamanan Input
- **Tampilan layar**: Klik tab **Rumus & Cara Kerja**, gulir perlahan memperlihatkan tiga rumus turunan, syarat diferensiabel, dan tabel format masukan.
- **Narasi**:
  > "Sebelum menghitung, pada tab Rumus & Cara Kerja tersedia ringkasan tiga aturan utama yang dipakai aplikasi: aturan pangkat $\frac{d}{dx}(x^n) = nx^{n-1}$, aturan hasil kali $(uv)' = u'v + uv'$, dan aturan hasil bagi $(u/v)' = (u'v - uv')/v^2$ untuk $v(x) \neq 0$. Selain itu, ada syarat diferensiabilitas di $x = a$, yaitu fungsi harus kontinu di $a$ dan turunan kiri serta kanannya ada, hingga, dan bernilai sama. Seluruh ekspresi diproses oleh parser recursive-descent buatan sendiri tanpa `eval` ataupun `sympify`."

## 01:35 – 02:55 | Demo Tab Turunan (Pangkat, Hasil Kali, Hasil Bagi & Lubang)
- **Tampilan layar**: Kembali ke tab **Turunan**.
  1. Klik tombol contoh cepat **`4x² + 3x − 2 (Pangkat)`**. Tunjukkan pratinjau LaTeX, badge **Aturan Pangkat**, Langkah 1–3, hasil akhir $8x + 3$, grafik, dan tabel verifikasi numerik.
  2. Ketik manual **`(2x+1)(x-3)`** lalu tekan **Enter** / klik **Hitung Turunan**. Tunjukkan aplikasi otomatis memilih **Aturan Hasil Kali** ($u = 2x+1, v = x-3$) dan memperoleh $f'(x) = 4x - 5$.
  3. Klik tombol contoh cepat **`(x+1)/(x−2) (Hasil Bagi)`**. Tunjukkan **Aturan Hasil Bagi**, hasil $\frac{-3}{(x-2)^2}$, catatan domain $x \neq 2$, dan grafik dengan garis putus-putus asimtot vertikal di $x = 2$ tanpa garis menyambung melewati asimtot.
  4. Klik **`(x²−1)/(x−1) (Lubang)`**. Tunjukkan hasil aturan hasil bagi beserta bentuk sederhananya $f'(x) = 1$ untuk $x \neq 1$, dan bulatan kosong (lubang) pada grafik di $x = 1$.
- **Narasi**:
  > "Aplikasi memilih aturan secara otomatis dari struktur fungsi yang diketik. Pada `(x+1)/(x-2)`, penyebut nol di $x = 2$ otomatis dideteksi sehingga grafik tidak menyambung melewati asimtot. Sementara pada `(x^2-1)/(x-1)`, karena ada faktor persekutuan $(x-1)$, aplikasi menampilkan hasil aturan hasil bagi maupun bentuk sederhananya $1$, tetapi tetap memberi peringatan bahwa ada lubang di $x = 1$."

## 02:55 – 03:40 | Demo Penanganan Input Tidak Valid
- **Tampilan layar**: Masih di tab **Turunan**, ketik dan kirim:
  1. **`(x+1)/0`** -> pesan *"Penyebut bernilai nol, fungsi tidak terdefinisi."*
  2. **`x+1/x-2`** -> pesan petunjuk penggunaan tanda kurung `(x+1)/(x-2)`.
  3. **`__import__('os')`** -> ditolak oleh parser aman dengan pesan ramah.
- **Narasi**:
  > "Jika pengguna memasukkan pembagian dengan nol, penulisan ambigu tanpa kurung, atau karakter maupun identifier ilegal seperti percobaan kode Python, parser menolaknya dengan pesan yang jelas tanpa crash."

## 03:40 – 05:45 | Demo Tab Diferensiabilitas Fungsi Potongan
- **Tampilan layar**: Pindah ke tab **Diferensiabilitas**.
  1. Klik contoh cepat **`Diferensiabel (x², 2x−1, a=1)`**. Tunjukkan ringkasan metrik ($f(1)=1$, limit kiri $= 1$, limit kanan $= 1$, turunan kiri $= 2$, turunan kanan $= 2$), kesimpulan **Diferensiabel**, grafik dengan titik penuh dan garis singgung mulus, serta tabel hasil bagi selisih.
  2. Klik **`Patahan (x², 3x−2, a=1)`**. Tunjukkan fungsi tetap kontinu ($1$), tetapi turunan kiri ($2$) $\neq$ turunan kanan ($3$), sehingga **Tidak Diferensiabel (Patahan)**. Perlihatkan dua garis singgung satu sisi yang membentuk sudut pada grafik.
  3. Klik **`Tak Kontinu (3x−1, 2x+1, a=0)`**. Tunjukkan limit kiri ($-1$) $\neq f(0)$ ($1$), sehingga fungsi tidak kontinu dan turunan satu sisi tidak ada. Perlihatkan bulatan penuh untuk $f(0) = 1$ dan bulatan kosong untuk limit kiri $-1$.
  4. Ubah input secara manual ke cabang kiri **`x^2`**, cabang kanan **`x - 1/4`**, dan **`a = 1/2`**, lalu klik **Periksa Diferensiabilitas**. Tunjukkan dukungan input pecahan menghasilkan $f'(1/2) = 1$ (**Diferensiabel**).
- **Narasi**:
  > "Pada tab Diferensiabilitas, kita bisa menguji tiga skenario utama: mulus dan diferensiabel, kontinu tapi berpatahan, serta tidak kontinu. Terakhir, saya isi manual input pecahan $a = 1/2$ dengan $f_1(x) = x^2$ dan $f_2(x) = x - 1/4$. Karena seluruh perhitungan memakai `Fraction` eksak, nilai $f(1/2) = 1/4$, limit kiri/kanan $= 1/4$, dan turunan kiri/kanan sama-sama tepat $1$."

## 05:45 – 06:30 | Penutup & Verifikasi Ketepatan
- **Tampilan layar**: Kembali sebentar ke tab **Turunan** untuk menunjukkan hasil sebelumnya masih tersimpan (state tidak hilang saat berpindah tab), lalu sorot blok **Verifikasi Numerik Otomatis**.
- **Narasi**:
  > "Terlihat hasil di tab Turunan tetap tersimpan saat berpindah tab. Di bagian bawah juga tersedia verifikasi numerik otomatis dengan hasil bagi selisih sangat kecil, selain verifikasi silang terhadap SymPy pada suite `pytest`. Sekian demo aplikasi Kasus D, terima kasih."
