# Analisis Perbandingan Efisiensi Algoritma Quickselect (Iteratif dan Rekursif) dengan Full Sorting (Merge Sort) dalam Pencarian Track ke-K Terpopuler dan Kandidat Top-K pada Dataset Spotify

Repositori ini berisi implementasi program, panduan penggunaan, serta dokumentasi hasil pengujian Tugas Besar mata kuliah **Analisis Kompleksitas Algoritma (CII2C2)** Semester Ganjil 2026/2027, Program Studi Sains Data, Fakultas Informatika, Telkom University Bandung.

---

## Identitas Kelompok
| Keterangan | Detail |
| :--- | :--- |
| **Mata Kuliah** | Analisis Kompleksitas Algoritma (CII2C2) |
| **Kelas** | DS-49-01 |
| **Kelompok** | 12 |
| **Dosen Pengampu** | Moch Nurul Indra Al Fauzan, S.Kom., M.Eng. |
| **Anggota 1** | Aufa Fatah Majid — `103052500093` |
| **Anggota 2** | Fadzlan Masyian — `103052500048` |

---

## Deskripsi Studi Kasus & Algoritma
Aplikasi terminal `quickselect_spotify.py` membandingkan efisiensi algoritma **Quickselect (Partisi 3-Arah / Dutch National Flag)** versi **Iteratif** dan **Rekursif** terhadap pendekatan **Full Sorting (Merge Sort)** untuk mencari lagu terpopuler peringkat ke-$k$ serta mengekstrak kandidat *Top-K* berdasarkan skor `popularity` tanpa mengurutkan seluruh dataset Spotify (`spotify-tracks-dataset-detailed.csv`).

* **Prapemrosesan Data:** Dari 114.000 baris mentah CSV, dihapus 1 baris *null/invalid* (indeks 65900) dan 24.259 baris duplikat `track_id` (21,28%), menyisakan **89.740 lagu unik bersih**.
* **Operasi Dasar $C(n)$:** Perbandingan skor `popularity` elemen terhadap pivot (pada `partisi_3way_desc`) dan perbandingan antar elemen kiri–kanan saat proses penggabungan (pada `merge_sort_desc`).

### Ringkasan Kompleksitas Teoritis
| Algoritma | Best Case | Average Case | Worst Case | Ruang Tambahan |
| :--- | :---: | :---: | :---: | :---: |
| **Quickselect Iteratif** | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n^2)$ | $O(1)$ *(in-place)* |
| **Quickselect Rekursif** | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n^2)$ | $O(\log n)$ avg / $O(n)$ worst |
| **Top-K (`dapatkan_top_k`)** | $\Theta(n + k \log k)$ | $\Theta(n + k \log k)$ | $\Theta(n^2 + k \log k)$ | $O(n)$ salinan + $O(1)$/$O(\log n)$ |
| **Full Sorting (Merge Sort)** | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $O(n)$ |

---

## Struktur Repositori
```text
TUBES-AKA-Kelompok-12/
├── quickselect_spotify.py
├── spotify-tracks-dataset-detailed.csv
├── README.md
└── screenshots/
    ├── 01_tampilan_utama.png
    ├── 02_hasil_iteratif.png
    ├── 03_hasil_rekursif.png
    ├── 04_tabel_running_time_n.png
    ├── 05_grafik_perbandingan_n.png
    ├── 06_tabel_variasi_k.png
    ├── 07_grafik_variasi_k.png
    └── 08_grafik_best_avg_worst.png
```

---

## Cara Menjalankan Program
1. Pastikan **Python 3.x** dan pustaka **Matplotlib** sudah terpasang:
   ```bash
   pip install matplotlib
   ```
2. Pastikan file `spotify-tracks-dataset-detailed.csv` berada satu folder dengan `quickselect_spotify.py`. Dataset publik dapat diunduh melalui [Kaggle: Spotify Tracks Dataset](https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset).
3. Jalankan program melalui terminal:
   ```bash
   python quickselect_spotify.py
   ```

---

## Dokumentasi & Screenshot

### 1. Tampilan Utama Aplikasi
Saat dijalankan, fungsi `baca_dataset()` otomatis membersihkan dataset dari 114.000 baris mentah menjadi 89.740 lagu unik bersih, lalu menampilkan 6 menu interaktif: pencarian tunggal/Top-K, benchmark variasi $n$, benchmark variasi $k$, uji skenario Best/Average/Worst Case, serta visualisasi grafik.

![Tampilan Utama Aplikasi](screenshots/01_tampilan_utama.png)

### 2. Hasil Menggunakan Versi Iteratif
Pengujian Menu 1 dengan $n = 10.000$ dan $k = 10$ menggunakan Quickselect Iteratif menemukan lagu **Talk that Talk — TWICE** (`popularity = 86`) dalam **28.887 perbandingan** (`15,3974 ms`), serta menampilkan daftar kandidat Top-10 tanpa *full sorting*.

![Hasil Quickselect Iteratif](screenshots/02_hasil_iteratif.png)

### 3. Hasil Menggunakan Versi Rekursif
Pengujian Menu 1 dengan $n = 10.000$ dan $k = 10$ menggunakan Quickselect Rekursif menemukan lagu **INDUSTRY BABY (feat. Jack Harlow) — Lil Nas X;Jack Harlow** (`popularity = 86`) dalam **16.408 perbandingan** (`20,3641 ms`), serta menampilkan daftar kandidat Top-10 secara konsisten.

![Hasil Quickselect Rekursif](screenshots/03_hasil_rekursif.png)

### 4. Tabel Running Time untuk Berbagai Ukuran Input ($n$)
Pengujian Menu 2 mengukur rata-rata dari 10 percobaan untuk $n = 10$ hingga $n = 50.000$ ($k = 10\%$ dari $n$). Pada $n = 50.000$, Quickselect Iteratif (`64,7455 ms`) dan Rekursif (`65,7056 ms`) berjalan **5,55× dan 5,47× lebih cepat** daripada Merge Sort (`359,6285 ms`) dengan jumlah perbandingan $C(n)$ **5,49× lebih sedikit** (`126.214,6` vs `692.528,0`).

![Tabel Running Time Variasi n](screenshots/04_tabel_running_time_n.png)

### 5. Grafik Perbandingan Running Time
Grafik kiri menunjukkan kurva Quickselect Iteratif dan Rekursif bergerak linear $\Theta(n)$ dan sangat berimpit, sedangkan grafik kanan memperlihatkan celah kinerja yang semakin melebar terhadap Full Sorting (Merge Sort) yang tumbuh $\Theta(n \log n)$.

![Grafik Perbandingan Running Time](screenshots/05_grafik_perbandingan_n.png)

### 6. Pengujian Tambahan: Variasi Nilai $k$ dan Skenario Best/Average/Worst *(Opsional)*
* **Variasi Nilai $k$ ($n = 50.000$):** Full Sorting selalu menjalankan `692.528` perbandingan, sedangkan Quickselect konsisten **4,28× hingga 9,44× lebih cepat** di seluruh variasi posisi $k$.
* **Skenario Best / Average / Worst ($n = 1.000$):** Jumlah perbandingan terkonfirmasi eksak: $C(1000) = 1.000$ (Best), `3.756,8` (Average), dan `500.500` $= n(n+1)/2$ (Worst).

![Tabel Variasi k](screenshots/06_tabel_variasi_k.png)
![Grafik Variasi k](screenshots/07_grafik_variasi_k.png)
![Grafik Skenario Best Average Worst](screenshots/08_grafik_best_avg_worst.png)

---

## Kesimpulan Singkat
1. **Validasi Kompleksitas:** Quickselect terbukti secara teoritis dan empiris memiliki kompleksitas waktu rata-rata $\Theta(n)$ dan kasus terburuk $\Theta(n^2)$, sesuai penurunan notasi Sigma (iteratif) dan substitusi mundur (rekursif).
2. **Efisiensi terhadap Full Sorting:** Untuk pencarian lagu ke-$k$ maupun kandidat Top-K tanpa mengurutkan seluruh dataset, Quickselect jauh lebih unggul dibandingkan Merge Sort ($\Theta(n \log n)$).
3. **Iteratif vs Rekursif:** Keduanya memiliki performa rata-rata yang setara, namun **Quickselect Iteratif** lebih direkomendasikan untuk skala besar karena penggunaan memori konstan $O(1)$ dan bebas risiko *stack overflow*.

---

## Referensi
* Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press.
* Hoare, C. A. R. (1961). Algorithm 65: Find. *Communications of the ACM*, 4(7), 321–322.
* Pandya, M. (2022). *Spotify Tracks Dataset*. Kaggle. https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset