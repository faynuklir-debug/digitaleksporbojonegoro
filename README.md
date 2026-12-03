# Beyond Invisible Trade — Bojonegoro Policy Geo-Dashboard

Democratizing Global Market Access for Local MSMEs through E-Commerce, Big Data, and Artificial Intelligence as a Strategy for Economic Growth in Bojonegoro : A Policy Geo-Dashboard Approach.

## Jalankan lokal

Gunakan Python 3.11 atau 3.12. Dari folder ini:

```bash
pip install -r requirements.txt
python geo_pipeline.py --download
streamlit run app.py
```

## Google Colab

Buka notebook `Colab_Beyond_Invisible_Trade.ipynb` yang dibagikan bersama ZIP. Unggah ZIP proyek saat diminta. Notebook menginstal dependensi, mencoba mengunduh geometri provinsi Indonesia, melakukan join, mengemas ulang ZIP untuk GitHub, dan menjalankan Streamlit. Akses proxy Colab bergantung pada sesi/browser. Untuk deploy permanen gunakan Streamlit Community Cloud.

## GitHub / Streamlit Community Cloud

1. Ekstrak ZIP, unggah isi folder proyek (termasuk `data/` dan `.streamlit/`) ke root repositori GitHub. Jangan hanya mengunggah ZIP.
2. Di https://share.streamlit.io/ buat aplikasi dengan repositori tersebut, branch yang benar, dan main file `app.py`.
3. Jika belum menjalankan persiapan geometri melalui Colab, gunakan tombol **Muat batas provinsi otomatis** di aplikasi. Untuk penyimpanan permanen, jalankan `python geo_pipeline.py --download` di komputer/Colab dan commit file baru di `data/geo/`.
4. Jangan publikasikan data bila belum memiliki izin distribusi. Aplikasi tidak melakukan autentikasi sendiri.

## Data dan interpretasi

- `data/trends_id.csv` dan `data/trends_world.csv`: Google Trends kata *bojonegoro*, 1 Januari–3 Desember 2026 sesuai nama ekspor. Skor 0–100 relatif, bukan penjualan atau tujuan pengiriman. Indonesia dikeluarkan dari peringkat negara luar negeri; semua seri pada batas Top 3 ditampilkan. Tidak ada data produk × wilayah.
- `data/top25_domestik.csv` dan `data/top25_internasional.csv`: dua ringkasan BERTopic asli. Nama topik dan ID tidak sebanding antarmodel; tidak digabungkan secara paksa dengan kategori seragam.
- `data/klassen_sold_num.csv`: sumber otoritatif panel kategori seragam, sold_num, pangsa, kuadran, ambang, coverage dan strategi. Nilai aktual dan prediksi OLS dibedakan. 0 ketika tidak teramati adalah nol dalam sampel, bukan bukti tidak ada pasar. NA dipertahankan. Tidak ada rasio harga valid pada berkas ini, sehingga ukuran bubble tetap seragam. Nilai estimasi internasional sangat dominan; hasil eksploratif.
- `data/geo/naturalearth/`: shapefile Natural Earth resolusi rendah yang tersedia secara lokal (public domain; https://www.naturalearthdata.com/about/terms-of-use/). Sebelas dari dua belas wilayah Trends dunia cocok dengan poligon; Singapura ditampilkan sebagai titik referensi karena tidak tercakup. Geometri tidak diklaim sebagai batas administratif terbaru.
- `geo_pipeline.py`: mencoba geometri provinsi dari URL di HTML referensi (superpikar/indonesia-geojson) atau geoBoundaries ADM1 (https://www.geoboundaries.org/). Setelah berhasil, file sumber dan join disimpan di `data/geo/`, dengan audit nama yang cocok. Unduhan ini belum dijalankan dalam lingkungan offline pembuat paket. Jika gagal, peta nasional menggunakan outline Indonesia Natural Earth dan titik referensi 34 provinsi, bukan poligon provinsi. Titik merupakan lokasi referensi perkiraan, bukan centroid administratif. Periksa vintage dan lisensi sumber yang berhasil diunduh sebelum redistribusi.
- `referensi_desain.html`: prototipe pengguna, disimpan tidak berubah sebagai referensi, bukan aplikasi final.

## Validasi paket

Sintaks Python, pembacaan semua CSV, join shapefile dunia, audit fallback nasional, top region beserta seri, konstruksi grafik Plotly dan serialisasi figure telah diuji dengan data yang diberikan. Streamlit tidak tersedia dalam lingkungan pengujian offline, sehingga rendering aplikasi dalam browser dan pengunduhan batas provinsi harus diuji di Colab/deployment. Tidak ada layanan yang telah dideploy.
