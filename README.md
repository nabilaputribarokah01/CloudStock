# CloudStock — inventaris berbasis container

Nabila Putri Barokah · 24/541890/TK/60132 · Teknologi Informasi UGM  
Cloud Computing · Track B · [Repository asal](https://github.com/nabilaputribarokah01/CloudStock)

Petugas mencatat nama, jumlah, dan lokasi barang lewat REST API. Satu host EC2 menjalankan Flask dan PostgreSQL di container terpisah. Dokumen ini mendeskripsikan implementasi yang ditunjukkan pada bukti 26 November 2026. Revisi dokumentasi dan uji tambahan tersedia di paket pengumpulan.

![Arsitektur aktual CloudStock](Architecture.png)

## Lingkungan dan keputusan desain

| Komponen | Implementasi dan alasan |
|---|---|
| AWS Academy Lab CI/CD | Cloud9 menyediakan CloudStockIDE setelah izin membuat EC2 langsung ditolak. Tugas menyebut Learner Lab. Penerimaan substitusi lab belum terkonfirmasi. |
| Amazon EC2 | t3.small, Amazon Linux 2023, us-east-1a. Satu mesin menyederhanakan deploy dan demo. Gangguan host memengaruhi API dan DB bersama-sama. |
| VPC dan security group | LabVPC, Public Subnet1. Operator mengakses API dari terminal host pada loopback. Rincian inbound rules aktual belum tersedia. |
| Docker dan PostgreSQL 16 | Bridge cloudstock-net menghubungkan API ke DB. Port 5432 tidak dipetakan ke host. Volume cloudstock-data memisahkan data dari siklus hidup container. Kehilangan disk host tetap berisiko. |
| Amazon ECR | Repository privat cloudstock-api di us-east-1 untuk image v1. Alur aktual membangun image pada host lalu mendorongnya ke ECR. |
| Akses aplikasi | Tidak ada login pengguna. Kontrol akses demo bertumpu pada sesi host dan binding API ke 127.0.0.1. Flask development server digunakan untuk lab. |

## Menjalankan deployment

1. Pada host Linux milik proyek yang diizinkan lab, siapkan Docker yang aktif, sudo, Git, Bash, OpenSSL, curl, dan Python 3. Host memerlukan akses untuk menarik base image dan menginstal dependensi. Gunakan sesi AWS Academy atau role yang disediakan lab untuk ECR. Jangan masukkan kredensial ke file proyek.
2. Ekstrak ZIP dan masuk ke folder CloudStock. Untuk memulihkan salinan Git beserta riwayatnya dari folder induk, jalankan perintah berikut lalu masuk ke hasil clone.

       git clone CloudStock.bundle CloudStock-git
       cd CloudStock-git

3. Jalankan dari root proyek.

       bash deploy.sh
       sudo docker ps
       curl -i http://127.0.0.1:8080/health

   Script membuat network dan volume, menghasilkan password acak ke .env berizin terbatas, membangun image, lalu menjalankan DB dan API. Pertahankan .env selama memakai volume lama. Log health berisi HTTP 200 dan database connected ketika DB dapat diakses.
4. Untuk publikasi image pada registry privat, buat repository cloudstock-api di Amazon ECR pada us-east-1 menggunakan akun lab. Siapkan AWS CLI lalu jalankan:

       bash push-ecr.sh us-east-1

   Simpan hasil verifikasi digest. Tag v1 bisa berubah bila dipush ulang. Digest mengidentifikasi image secara spesifik.

## Kontrak API

Base URL host AWS: http://127.0.0.1:8080. Body POST dan PUT berupa JSON, misalnya `{"name":"Keyboard","quantity":10,"location":"Rak A"}`. Name dan location wajib berupa teks 1–100 karakter setelah trim. Quantity harus integer 0–2147483647. ID dibuat PostgreSQL.

| Method dan route | Berhasil | Kondisi lain |
|---|---|---|
| GET /health | 200, status ok setelah SELECT 1 | 503 saat DB gagal |
| POST /items | 201, objek baru dengan id | 400 untuk input invalid |
| GET /items | 200, daftar urut id | 503 saat DB gagal |
| PUT /items/{id} | 200, objek hasil perubahan | 400 input invalid, 404 ID tidak ditemukan |
| DELETE /items/{id} | 200, properti deleted berisi id | 404 ID tidak ditemukan |

## Evaluasi pada host demo

Jalankan pada data demo. Tes membuat barang dengan nama unik, memperbarui stok, memeriksa input invalid, dan menghapus barang ujinya. Simpan log tanpa mengaktifkan shell tracing. Perintah recovery sengaja menghentikan DB sebentar dan menyalakannya kembali.

    set -o pipefail
    python3 tests/verify.py --docker-recovery | tee evidence/aws-recovery.txt
    sudo docker ps --format 'table {{.Names}}\t{{.Ports}}'
    sudo docker inspect cloudstock-db --format '{{range .Mounts}}{{println .Name .Destination}}{{end}}'

Pada terminal AWS, ambil bukti 503 saat DB berhenti, 200 sesudah pulih, serta ID, jumlah, dan lokasi sebelum dan sesudah gangguan. Simpan screenshot inbound rules di EC2 Console. Hindari menyalin output docker inspect lengkap karena memuat variabel lingkungan.

## Bukti dan batas evaluasi

- [Bukti AWS](evidence/AWS_Evidence.pdf) mencakup lingkungan Cloud9, status EC2, pemetaan port, CRUD, ECR dan permintaan stop. Tangkapan layar terpilih berasal dari bukti asli 26 November.
- [Log uji lokal](evidence/local-integration.txt) mencatat HTTP nyata dari Flask dan PostgreSQL 16.2, termasuk kegagalan dan pemulihan proses database. Pengujian ini tidak menjalankan Docker atau AWS.
- [Laporan evaluasi](docs/Laporan_CloudStock.pdf) dan [diagram vektor](Architecture.svg). [Video demo MP4](docs/Demo_CloudStock.mp4) tersedia dalam ZIP pengumpulan dan direktori docs.
- Bukti terakhir EC2 menunjukkan Stopping. Status Stopped, penghapusan storage berbayar, pemulihan pada AWS, dan akses video dari akun penilai belum diverifikasi.

## Cleanup setelah bukti dan video tersimpan

1. Salin log dan bukti yang dibutuhkan keluar dari instance, lalu tutup Cloud9. Untuk jeda sementara, pilih instance CloudStock di EC2 Console, pilih Stop instance, lalu tunggu Stopped. Verifikasi region dan nama resource.
2. Untuk menutup proyek secara permanen, pastikan data inventaris sudah diekspor bila diperlukan. Jika environment dimiliki Cloud9, hapus environment CloudStockIDE melalui Cloud9 sesuai izin lab. Periksa EC2 dan EBS untuk memastikan instance dan volume khusus proyek tidak tertinggal. Menghapus volume menghapus data.
3. Pada ECR privat, pilih repository khusus cloudstock-api dan hapus image serta repository bila proyek selesai. Periksa kembali resource proyek di region us-east-1. Pertahankan resource bersama atau bawaan lab.
4. Simpan screenshot status akhir, cek pemakaian kredit yang dilaporkan lab, lalu akhiri sesi. Akun penilai tetap memerlukan akses ke repo dan video setelah lab dimatikan.
