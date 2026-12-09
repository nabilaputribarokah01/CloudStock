# Narasi video CloudStock

## CloudStock

Inventaris barang  /  Nabila Putri Barokah

CloudStock adalah proyek inventaris untuk petugas yang perlu mengetahui tiga hal: apa nama barangnya, berapa stoknya, dan di mana barang disimpan. Demo ini menggabungkan tangkapan layar dari implementasi Amazon Web Services pada dua puluh enam November, dan respons aktual dari pengujian lokal lanjutan.

## Lingkungan AWS

AWS Console  /  Cloud9

Pada halaman Environments, CloudStockIDE berhasil dibuat. Implementasi memakai lab CI CD dari AWS Academy. Saat pembuatan mesin secara langsung dibatasi oleh izin akun lab, Cloud sembilan menyediakan lingkungan pengembangan dengan mesin yang bisa dipakai sebagai host Docker. Penggunaan lab alternatif ini tercatat di laporan.

## Mesin yang menjalankan aplikasi

AWS Console  /  EC2

Di halaman EC dua, instance proyek menggunakan tipe T tiga small. Status pemeriksaan menunjukkan tiga dari tiga pemeriksaan berhasil. Kedua layanan ditempatkan pada satu mesin agar mudah dikelola. Konsekuensinya, jika mesin berhenti, aplikasi dan basis data sama sama terdampak.

## Koneksi API dan PostgreSQL

Terminal Cloud9  /  AWS

Di terminal Cloud sembilan, perhatikan kolom ports. Port delapan puluh delapan puluh pada aplikasi terikat ke alamat loopback. Basis data hanya menampilkan port internal. Operator melakukan permintaan dari terminal host. Health check menjalankan kueri ke basis data, sehingga respons sukses menunjukkan koneksi benar benar berfungsi.

## Image aplikasi

AWS Console  /  Amazon ECR

Pada halaman Images, repository privat menyimpan image aplikasi dengan tag versi satu. Di implementasi ini, host membangun image dan menjalankan container secara lokal, lalu mengirim salinannya ke registry. Pemisahan ini memungkinkan image disimpan untuk deployment berikutnya. Data inventaris tetap berada di volume PostgreSQL.

## Membuat dan mengubah barang

Log HTTP aktual  /  pengujian lokal

Sekarang kita lihat pengujian lokal menggunakan aplikasi Flask dan PostgreSQL asli. Permintaan membuat barang menghasilkan status dua ratus satu. Barang mendapat identitas satu, stok tujuh, dan lokasi rak A. Sesudah pembaruan, identitasnya tetap satu, tetapi stok menjadi dua belas dan lokasinya berpindah ke rak B.

## Validasi dan gangguan database

Log HTTP aktual  /  pengujian lokal

Permintaan berisi stok negatif dan perubahan dengan nama kosong sama sama menghasilkan empat ratus. Berikutnya proses basis data sengaja dihentikan. Pemeriksaan kesehatan dan pembacaan inventaris menghasilkan lima ratus tiga. Pengguna menerima pesan bahwa basis data tidak tersedia.

## Pemulihan dan persistensi

Log HTTP aktual  /  pengujian lokal

Setelah basis data dinyalakan kembali, pemeriksaan kesehatan kembali sukses. Pembacaan inventaris mengembalikan identitas satu dengan jumlah dua belas di rak B. Jadi yang dibuktikan bukan hanya server kembali merespons. Perubahan terakhir pada barang juga bertahan melewati penghentian dan pemulihan proses basis data.

## Penghapusan dan penutupan lab

Hasil uji lokal  /  bukti AWS

Terakhir, barang uji dihapus. Daftar inventaris menjadi kosong dan penghapusan ulang menghasilkan status empat ratus empat. Pada AWS, bukti terakhir mencatat permintaan stop dalam status stopping. Status akhir instance dan penyimpanan berbayar perlu diperiksa kembali melalui akun lab. Seluruh kode, instruksi, dan bukti terlampir dalam paket CloudStock.
