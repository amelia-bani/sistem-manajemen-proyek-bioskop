# Website manajemen proyek bioskop

Aplikasi belajar lokal: CPM, PERT, AON, Gantt, simulasi dan ekspor Excel.
Bukan aplikasi penjualan tiket bioskop. Data contoh adalah asumsi pembelajaran.

## Menjalankan (Windows CMD)
1. Pasang Python 3.11 atau 3.12 dan editor kode.
2. Buka terminal di direktori ini.
3. `python -m venv .venv`
4. `.venv\Scripts\activate.bat`
5. `python -m pip install -r requirements.txt`
6. `python -m streamlit run app.py`

macOS/Linux: aktivasi menggunakan `source .venv/bin/activate`.
Jika perintah python tidak tersedia, coba python3 (macOS/Linux) atau py (Windows).

## Pemakaian pertama
1. Manajemen Proyek: buat PRJ-001. Target = tanggal mulai + 27 hari.
2. Data Aktivitas: tekan Isi / reset dengan 12 aktivitas contoh.
3. Dashboard: periksa 12 aktivitas, 24 hari, 9 aktivitas kritis.
4. Analisis CPM: A-B-D-G-H-I-J-K-L.
5. Analisis PERT: TE proyek 25.4166667; probabilitas target 27 sekitar 86.49%.
6. Jaringan Proyek dan Gantt Chart: periksa aktivitas paralel dan warna kritis.
7. Simulasi: buat tiga skenario contoh, kemudian pilih dataset hasilnya.
8. S1=26 hari, S2=26 hari, S3=23 hari. Skenario tidak kumulatif.
9. Laporan: pilih dataset aktif, unduh Excel dan cadangan JSON.
10. Uji simpan/muat dengan menghentikan server lalu membuka ulang aplikasi.

## Memahami modul
- engine.py: contoh data, validasi, CPM, semua jalur kritis tersambung, PERT.
- app.py: sembilan menu, penyimpanan JSON, visualisasi, simulasi, ekspor.
- test_engine.py: pengujian algoritma otomatis.
- requirements.txt: dependensi.

## Pengujian
Jalankan `python -m unittest -v test_engine.py`.
Uji UI secara manual: proyek baru, simpan/muat, edit aktivitas, input invalid,
diagram diperbarui, skenario tidak merusak baseline, unduhan Excel/CSV/PNG.

## Penyimpanan
Data disimpan otomatis pada data/proyek.json relatif ke lokasi aplikasi.
Jangan menghapus folder data bila ingin mempertahankan proyek.
Untuk memulihkan cadangan JSON, hentikan aplikasi, buat salinan data lama,
kemudian ganti data/proyek.json dengan cadangan yang valid. Buka ulang aplikasi.
Versi ini untuk satu pengguna lokal; belum ada login, kolaborasi, atau locking.
Jangan menganggap penyimpanan file lokal sebagai penyimpanan persisten di cloud.

## Asumsi dan batasan
- Hari kalender; awal = 0; finish-to-start tanpa lag.
- Durasi aktivitas > 0; milestone nol belum didukung oleh formulir.
- Kapasitas sumber daya tidak dimodelkan.
- PERT menggunakan normal dan independensi pada satu jalur tetap.
- Bila beberapa jalur kritis PERT: tampilkan probabilitas per jalur, bukan probabilitas gabungan.
- Ubah durasi CPM tidak otomatis mengubah a/m/b. Centang opsi PERT jika diperlukan.
- Semua jalur kritis ditelusuri; jumlah jalur bisa besar pada jaringan bercabang.
- Simpan perubahan aktivitas menghapus skenario lama; ekspor/cadangkan dahulu.
- Laporan Excel berisi tabel, jadwal dan catatan; gambar Gantt ekspor terpisah
  lewat ikon kamera Plotly. Belum ada ekspor PDF atau penyisipan gambar dalam Excel.
- Kesimpulan model pada ekspor hanya ringkasan sederhana, perlu analisis kelompok.

## Tahapan membangun sendiri
1. Tampilan Streamlit sederhana dan sidebar sembilan menu.
2. Form proyek dan penyimpanan.
3. Tabel aktivitas dan validasi.
4. Fungsi CPM, uji terhadap hitungan manual.
5. Fungsi PERT, uji terhadap hitungan manual.
6. Diagram AON dan Gantt dari keluaran CPM.
7. Salin baseline untuk simulasi dan hitung ulang.
8. Perbandingan ES/EF/LS/LF/slack.
9. Ekspor, pengujian UI, dokumentasi dan laporan.
