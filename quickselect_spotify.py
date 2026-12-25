import csv
import random
import time
import sys
import matplotlib.pyplot as plt

# Meningkatkan batas rekursi Python untuk pengujian skenario worst-case
sys.setrecursionlimit(10000)

NAMA_FILE_CSV = "spotify-tracks-dataset-detailed.csv"


def baca_dataset(nama_file):
    """
    Membaca dan membersihkan dataset Spotify dari file CSV ke dalam list of dictionary.
    Tahap cleaning (dilakukan di luar pengukuran running time algoritma):
    1. Menghapus baris dengan nilai kosong/null pada kolom penting
       (track_id, track_name, artists, popularity).
    2. Menghapus duplikat berdasarkan track_id (menyimpan skor popularity tertinggi
       jika berbeda) sambil tetap menjaga urutan asli baris agar tidak terurut.
    """
    lagu_unik = {}
    total_mentah = 0
    jumlah_null = 0
    jumlah_duplikat = 0

    try:
        with open(nama_file, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                total_mentah += 1
                try:
                    track_id = (row.get("track_id") or "").strip()
                    track_name = (row.get("track_name") or "").strip()
                    artists = (row.get("artists") or "").strip()
                    pop_str = (row.get("popularity") or "").strip()
                    genre = (row.get("track_genre") or "").strip()

                    # Hapus baris jika ada kolom penting yang kosong/null
                    if not track_id or not track_name or not artists or not pop_str:
                        jumlah_null += 1
                        continue

                    pop = int(float(pop_str))
                    item = {
                        "track_id": track_id,
                        "track_name": track_name,
                        "artists": artists,
                        "popularity": pop,
                        "track_genre": genre
                    }

                    # Deduplikasi berdasarkan track_id tanpa mengurutkan ulang data
                    if track_id in lagu_unik:
                        jumlah_duplikat += 1
                        # Simpan entri dengan popularity tertinggi jika skornya berbeda
                        if pop > lagu_unik[track_id]["popularity"]:
                            lagu_unik[track_id] = item
                    else:
                        lagu_unik[track_id] = item

                except (ValueError, KeyError):
                    jumlah_null += 1
                    continue
    except FileNotFoundError:
        print(f"[ERROR] File '{nama_file}' tidak ditemukan di folder yang sama!")
        sys.exit(1)

    data_lagu = list(lagu_unik.values())
    print(
        f"[CLEANING] Data mentah: {total_mentah:,} | "
        f"Null/invalid dihapus: {jumlah_null:,} | "
        f"Duplikat track_id dihapus: {jumlah_duplikat:,}"
    )
    random.Random(42).shuffle(data_lagu)
    return data_lagu


def partisi_3way_desc(arr, low, high, mode_pivot="acak"):
    """
    Partisi 3-arah (Dutch National Flag) secara descending berdasarkan popularity.
    Mode pivot:
    - 'acak'    : memilih pivot secara acak (untuk Average Case / pemakaian normal).
    - 'pertama' : memilih elemen indeks low (untuk simulasi Best Case & Worst Case).

    Operasi dasar C(n): perbandingan nilai popularity elemen terhadap pivot_val.
    Mengembalikan: (lt, gt, jumlah_perbandingan)
    """
    if mode_pivot == "pertama":
        pivot_idx = low
    else:
        pivot_idx = random.randint(low, high)

    pivot_val = arr[pivot_idx]["popularity"]
    lt = low
    i = low
    gt = high
    perbandingan = 0

    while i <= gt:
        val = arr[i]["popularity"]
        perbandingan += 1  # Operasi dasar: membandingkan elemen dengan pivot
        if val > pivot_val:
            arr[lt], arr[i] = arr[i], arr[lt]
            lt += 1
            i += 1
        elif val < pivot_val:
            arr[i], arr[gt] = arr[gt], arr[i]
            gt -= 1
        else:
            i += 1

    return lt, gt, perbandingan


def quickselect_iteratif(arr, k, mode_pivot="acak"):
    """
    Mencari lagu terpopuler ke-k (1-based) menggunakan pendekatan ITERATIF.
    - Best Case    : Theta(n)   -> C(n) = n
    - Average Case : Theta(n)   -> C(n) ~ 2n
    - Worst Case   : Theta(n^2) -> C(n) = n(n+1)/2
    - Kompleksitas Ruang Tambahan: O(1)

    Mengembalikan: (elemen_ke_k, total_perbandingan)
    """
    low = 0
    high = len(arr) - 1
    target = k - 1
    total_perbandingan = 0

    while low <= high:
        lt, gt, banding = partisi_3way_desc(arr, low, high, mode_pivot)
        total_perbandingan += banding

        if lt <= target <= gt:
            return arr[target], total_perbandingan
        elif target < lt:
            high = lt - 1
        else:
            low = gt + 1

    return None, total_perbandingan


def _quickselect_rekursif_helper(arr, low, high, target, mode_pivot="acak"):
    """Fungsi rekursif internal untuk Quickselect."""
    # Kasus dasar (base case): rentang pencarian habis
    if low > high:
        return None, 0

    # Partisi subarray saat ini -> menyumbang biaya linear pada level ini
    lt, gt, banding_sekarang = partisi_3way_desc(arr, low, high, mode_pivot)

    # Kasus dasar (base case): target tepat berada di blok pivot
    if lt <= target <= gt:
        return arr[target], banding_sekarang
    # Kasus rekursif: lanjut ke sisi kiri (nilai lebih besar)
    elif target < lt:
        hasil, banding_sub = _quickselect_rekursif_helper(arr, low, lt - 1, target, mode_pivot)
        return hasil, banding_sekarang + banding_sub
    # Kasus rekursif: lanjut ke sisi kanan (nilai lebih kecil)
    else:
        hasil, banding_sub = _quickselect_rekursif_helper(arr, gt + 1, high, target, mode_pivot)
        return hasil, banding_sekarang + banding_sub


def quickselect_rekursif(arr, k, mode_pivot="acak"):
    """
    Mencari lagu terpopuler ke-k (1-based) menggunakan pendekatan REKURSIF.
    - Best Case    : T(n) = n                 -> Theta(n)
    - Average Case : T(n) = T(n/2) + n        -> Theta(n)
    - Worst Case   : T(n) = T(n-1) + n        -> Theta(n^2)
    - Kompleksitas Ruang Tambahan: O(log n) rata-rata, O(n) worst-case (call stack)

    Mengembalikan: (elemen_ke_k, total_perbandingan)
    """
    return _quickselect_rekursif_helper(arr, 0, len(arr) - 1, k - 1, mode_pivot)


def dapatkan_top_k(arr, k, metode="iteratif", seed=None):
    """
    Mengembalikan daftar kandidat Top-K lagu paling populer tanpa mengurutkan seluruh dataset.
    Langkah 1: Partisi k elemen teratas di indeks 0..k-1 dengan Quickselect.
    Langkah 2: Urutkan hanya k elemen teratas tersebut agar peringkat tampil rapi.
    """
    salinan = arr.copy()
    if seed is not None:
        random.seed(seed)
    if metode == "rekursif":
        quickselect_rekursif(salinan, k)
    else:
        quickselect_iteratif(salinan, k)

    kandidat_top_k = salinan[:k]
    kandidat_top_k.sort(key=lambda x: (-x["popularity"], x["track_name"]))
    return kandidat_top_k


def merge_sort_desc(arr):
    """
    Algoritma pembanding Full Sorting (Merge Sort) descending.
    Relasi rekurensi worst-case: T(n) = 2T(n/2) + n - 1 -> Theta(n log n).
    Mengembalikan: (list_terurut, total_perbandingan)
    """
    if len(arr) <= 1:
        return arr, 0

    mid = len(arr) // 2
    kiri, banding_kiri = merge_sort_desc(arr[:mid])
    kanan, banding_kanan = merge_sort_desc(arr[mid:])

    hasil = []
    i = 0
    j = 0
    banding_gabung = 0

    while i < len(kiri) and j < len(kanan):
        banding_gabung += 1  # Operasi dasar: perbandingan saat merge
        if kiri[i]["popularity"] >= kanan[j]["popularity"]:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1

    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    total_banding = banding_kiri + banding_kanan + banding_gabung
    return hasil, total_banding


def full_sorting_baseline(arr, k):
    """Mencari elemen ke-k dengan mengurutkan seluruh dataset terlebih dahulu."""
    terurut, total_banding = merge_sort_desc(arr)
    return terurut[k - 1], total_banding


def jalankan_benchmark_average(data_lagu, daftar_n, jumlah_percobaan=10):
    """
    Mengukur running time rata-rata dan operasi dasar C(n) pada dataset asli Spotify
    (skenario Average Case dengan pivot acak) untuk berbagai ukuran masukan n.
    """
    hasil_benchmark = []
    print("\n" + "=" * 112)
    print("  TABEL BENCHMARK VARIASI UKURAN INPUT n — AVERAGE CASE (DATASET SPOTIFY)  ")
    print("=" * 112)
    print(
        f"{'Ukuran (n)':<11} | {'k':<6} | {'Iteratif (ms)':<14} | {'Rekursif (ms)':<14} | "
        f"{'Full Sort (ms)':<15} | {'C(n) Quickselect':<17} | {'C(n) Full Sort':<15}"
    )
    print("-" * 112)

    for n in daftar_n:
        if n < 1 or n > len(data_lagu):
            continue
        subset = data_lagu[:n]
        k = max(1, n // 10)  # Mengambil posisi ke-10% dari ukuran n

        waktu_iter, waktu_rec, waktu_sort = [], [], []
        ops_qs, ops_sort = [], []

        for percobaan in range(jumlah_percobaan):
            seed_uji = 1000 + percobaan

            c1 = subset.copy()
            random.seed(seed_uji)
            t0 = time.perf_counter()
            _, c_iter = quickselect_iteratif(c1, k, mode_pivot="acak")
            waktu_iter.append((time.perf_counter() - t0) * 1000.0)
            ops_qs.append(c_iter)

            c2 = subset.copy()
            random.seed(seed_uji)
            t0 = time.perf_counter()
            _, _ = quickselect_rekursif(c2, k, mode_pivot="acak")
            waktu_rec.append((time.perf_counter() - t0) * 1000.0)

            c3 = subset.copy()
            t0 = time.perf_counter()
            _, c_ms = full_sorting_baseline(c3, k)
            waktu_sort.append((time.perf_counter() - t0) * 1000.0)
            ops_sort.append(c_ms)

        avg_iter = sum(waktu_iter) / len(waktu_iter)
        avg_rec = sum(waktu_rec) / len(waktu_rec)
        avg_sort = sum(waktu_sort) / len(waktu_sort)
        avg_ops_qs = sum(ops_qs) / len(ops_qs)
        avg_ops_sort = sum(ops_sort) / len(ops_sort)

        hasil_benchmark.append({
            "n": n,
            "k": k,
            "iter_ms": avg_iter,
            "rec_ms": avg_rec,
            "sort_ms": avg_sort,
            "ops_qs": avg_ops_qs,
            "ops_sort": avg_ops_sort
        })
        print(
            f"{n:<11} | {k:<6} | {avg_iter:<14.4f} | {avg_rec:<14.4f} | "
            f"{avg_sort:<15.4f} | {avg_ops_qs:<17.1f} | {avg_ops_sort:<15.1f}"
        )

    print("=" * 112)
    return hasil_benchmark


def jalankan_benchmark_variasi_k(data_lagu, n_tetap, daftar_k, jumlah_percobaan=10):
    """
    Menguji beberapa nilai k pada ukuran dataset n yang tetap, lalu membandingkan
    Quickselect (Iteratif & Rekursif) dengan pendekatan Full Sorting (Merge Sort).
    """
    subset = data_lagu[:n_tetap]
    hasil_variasi_k = []

    print("\n" + "=" * 120)
    print(f"  TABEL BENCHMARK VARIASI NILAI k PADA n TETAP (n = {n_tetap:,} LAGU) — QUICKSELECT VS FULL SORTING  ")
    print("=" * 120)
    print(
        f"{'Nilai k':<10} | {'Pop':<4} | {'Iteratif (ms)':<14} | {'Rekursif (ms)':<14} | "
        f"{'Full Sort (ms)':<15} | {'C(n) Quickselect':<17} | {'C(n) Full Sort':<15} | {'Speedup':<8}"
    )
    print("-" * 120)

    for k in daftar_k:
        if k < 1 or k > n_tetap:
            continue

        waktu_iter, waktu_rec, waktu_sort = [], [], []
        ops_qs, ops_sort = [], []
        pop_hasil = None

        for percobaan in range(jumlah_percobaan):
            seed_uji = 5000 + percobaan

            c1 = subset.copy()
            random.seed(seed_uji)
            t0 = time.perf_counter()
            lagu_k, c_iter = quickselect_iteratif(c1, k, mode_pivot="acak")
            waktu_iter.append((time.perf_counter() - t0) * 1000.0)
            ops_qs.append(c_iter)
            pop_hasil = lagu_k["popularity"]

            c2 = subset.copy()
            random.seed(seed_uji)
            t0 = time.perf_counter()
            _, _ = quickselect_rekursif(c2, k, mode_pivot="acak")
            waktu_rec.append((time.perf_counter() - t0) * 1000.0)

            c3 = subset.copy()
            t0 = time.perf_counter()
            _, c_ms = full_sorting_baseline(c3, k)
            waktu_sort.append((time.perf_counter() - t0) * 1000.0)
            ops_sort.append(c_ms)

        avg_iter = sum(waktu_iter) / len(waktu_iter)
        avg_rec = sum(waktu_rec) / len(waktu_rec)
        avg_sort = sum(waktu_sort) / len(waktu_sort)
        avg_ops_qs = sum(ops_qs) / len(ops_qs)
        avg_ops_sort = sum(ops_sort) / len(ops_sort)
        speedup = avg_sort / avg_iter if avg_iter > 0 else 0.0

        hasil_variasi_k.append({
            "n": n_tetap,
            "k": k,
            "popularity": pop_hasil,
            "iter_ms": avg_iter,
            "rec_ms": avg_rec,
            "sort_ms": avg_sort,
            "ops_qs": avg_ops_qs,
            "ops_sort": avg_ops_sort,
            "speedup": speedup
        })
        print(
            f"{k:<10} | {pop_hasil:<4} | {avg_iter:<14.4f} | {avg_rec:<14.4f} | "
            f"{avg_sort:<15.4f} | {avg_ops_qs:<17.1f} | {avg_ops_sort:<15.1f} | {speedup:<7.2f}x"
        )

    print("=" * 120)
    return hasil_variasi_k


def buat_data_unik(n, urutan="desc"):
    """
    Membuat n data lagu dengan skor popularity unik untuk uji skenario ekstrem:
    - urutan='desc' -> [n, n-1, ..., 1] (memicu Best Case saat k=1 & pivot='pertama')
    - urutan='asc'  -> [1, 2, ..., n]   (memicu Worst Case saat k=1 & pivot='pertama')
    """
    if urutan == "asc":
        return [{"track_name": f"Track-{i}", "popularity": i} for i in range(1, n + 1)]
    return [{"track_name": f"Track-{i}", "popularity": i} for i in range(n, 0, -1)]


def jalankan_benchmark_skenario(daftar_n, jumlah_percobaan=5):
    """
    Menguji 3 skenario kompleksitas Quickselect (Iteratif & Rekursif) untuk k = 1:
    1. Best Case    : Data unik terurut desc, k=1, pivot='pertama' -> 1 partisi, C(n) = n       -> Theta(n)
    2. Average Case : Data unik acak, k=n//2, pivot='acak'         -> C(n) ~ 2n                -> Theta(n)
    3. Worst Case   : Data unik terurut asc, k=1, pivot='pertama'  -> C(n) = n(n+1)/2          -> Theta(n^2)
    """
    hasil_skenario = []
    print("\n" + "=" * 124)
    print("  TABEL UJI SKENARIO BEST, AVERAGE, DAN WORST CASE QUICKSELECT (ITERATIF VS REKURSIF)  ")
    print("=" * 124)
    print(
        f"{'n':<6} | {'Best It(ms)':<11} | {'Best Rec(ms)':<12} | {'C(n) Best':<10} | "
        f"{'Avg It(ms)':<10} | {'Avg Rec(ms)':<11} | {'C(n) Avg':<10} | "
        f"{'Worst It(ms)':<12} | {'Worst Rec(ms)':<13} | {'C(n) Worst':<10}"
    )
    print("-" * 124)

    for n in daftar_n:
        if n < 1:
            continue

        data_desc = buat_data_unik(n, urutan="desc")
        data_asc = buat_data_unik(n, urutan="asc")
        k_avg = max(1, n // 2)

        w_best_it, w_best_rec = [], []
        w_avg_it, w_avg_rec = [], []
        w_worst_it, w_worst_rec = [], []
        ops_best_list, ops_avg_list, ops_worst_list = [], [], []

        for percobaan in range(jumlah_percobaan):
            # --- 1. BEST CASE: data unik desc [n..1], k=1, pivot='pertama' ---
            d1 = data_desc.copy()
            t0 = time.perf_counter()
            _, c_b = quickselect_iteratif(d1, 1, mode_pivot="pertama")
            w_best_it.append((time.perf_counter() - t0) * 1000.0)
            ops_best_list.append(c_b)

            d2 = data_desc.copy()
            t0 = time.perf_counter()
            _, _ = quickselect_rekursif(d2, 1, mode_pivot="pertama")
            w_best_rec.append((time.perf_counter() - t0) * 1000.0)

            # --- 2. AVERAGE CASE: data unik diacak, k = n//2, pivot acak ---
            data_acak = data_desc.copy()
            random.seed(2000 + percobaan)
            random.shuffle(data_acak)

            seed_uji = 3000 + percobaan
            d3 = data_acak.copy()
            random.seed(seed_uji)
            t0 = time.perf_counter()
            _, c_a = quickselect_iteratif(d3, k_avg, mode_pivot="acak")
            w_avg_it.append((time.perf_counter() - t0) * 1000.0)
            ops_avg_list.append(c_a)

            d4 = data_acak.copy()
            random.seed(seed_uji)
            t0 = time.perf_counter()
            _, _ = quickselect_rekursif(d4, k_avg, mode_pivot="acak")
            w_avg_rec.append((time.perf_counter() - t0) * 1000.0)

            # --- 3. WORST CASE: data unik asc [1..n], k=1, pivot='pertama' ---
            d5 = data_asc.copy()
            t0 = time.perf_counter()
            _, c_w = quickselect_iteratif(d5, 1, mode_pivot="pertama")
            w_worst_it.append((time.perf_counter() - t0) * 1000.0)
            ops_worst_list.append(c_w)

            d6 = data_asc.copy()
            t0 = time.perf_counter()
            _, _ = quickselect_rekursif(d6, 1, mode_pivot="pertama")
            w_worst_rec.append((time.perf_counter() - t0) * 1000.0)

        baris = {
            "n": n,
            "best_it": sum(w_best_it) / len(w_best_it),
            "best_rec": sum(w_best_rec) / len(w_best_rec),
            "ops_best": sum(ops_best_list) / len(ops_best_list),
            "avg_it": sum(w_avg_it) / len(w_avg_it),
            "avg_rec": sum(w_avg_rec) / len(w_avg_rec),
            "ops_avg": sum(ops_avg_list) / len(ops_avg_list),
            "worst_it": sum(w_worst_it) / len(w_worst_it),
            "worst_rec": sum(w_worst_rec) / len(w_worst_rec),
            "ops_worst": sum(ops_worst_list) / len(ops_worst_list),
        }
        hasil_skenario.append(baris)

        print(
            f"{n:<6} | {baris['best_it']:<11.4f} | {baris['best_rec']:<12.4f} | {baris['ops_best']:<10.0f} | "
            f"{baris['avg_it']:<10.4f} | {baris['avg_rec']:<11.4f} | {baris['ops_avg']:<10.1f} | "
            f"{baris['worst_it']:<12.4f} | {baris['worst_rec']:<13.4f} | {baris['ops_worst']:<10.0f}"
        )

    print("=" * 124)
    print("Catatan: C(n) Best = n [Theta(n)], C(n) Avg ~ 2n [Theta(n)], C(n) Worst = n(n+1)/2 [Theta(n^2)].")
    return hasil_skenario


def tampilkan_grafik_average(hasil_benchmark):
    """Menampilkan dan menyimpan grafik perbandingan variasi n (Dataset Spotify)."""
    if not hasil_benchmark:
        print("[INFO] Belum ada data benchmark variasi n untuk divisualisasikan.")
        return

    list_n = [d["n"] for d in hasil_benchmark]
    list_iter = [d["iter_ms"] for d in hasil_benchmark]
    list_rec = [d["rec_ms"] for d in hasil_benchmark]
    list_sort = [d["sort_ms"] for d in hasil_benchmark]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Grafik 1: Quickselect Iteratif vs Rekursif
    axes[0].plot(list_n, list_iter, marker="o", linewidth=2, color="#008080",
                 label="Quickselect Iteratif — Θ(n) [Avg]")
    axes[0].plot(list_n, list_rec, marker="s", linewidth=2, linestyle="--", color="#E67E22",
                 label="Quickselect Rekursif — Θ(n) [Avg]")
    axes[0].set_title("Perbandingan Running Time: Iteratif vs Rekursif", fontweight="bold")
    axes[0].set_xlabel("Ukuran Masukan (n lagu)")
    axes[0].set_ylabel("Waktu Eksekusi Rata-rata (ms)")
    axes[0].grid(True, linestyle="--", alpha=0.4)
    axes[0].legend()

    # Grafik 2: Quickselect vs Full Sorting (Merge Sort)
    axes[1].plot(list_n, list_iter, marker="o", linewidth=2, color="#008080",
                 label="Quickselect Iteratif — Θ(n) [Avg]")
    axes[1].plot(list_n, list_rec, marker="s", linewidth=2, linestyle="--", color="#E67E22",
                 label="Quickselect Rekursif — Θ(n) [Avg]")
    axes[1].plot(list_n, list_sort, marker="^", linewidth=2, color="#C0392B",
                 label="Full Sorting (Merge Sort) — Θ(n log n)")
    axes[1].set_title("Quickselect Θ(n) [Avg] vs Full Sorting Θ(n log n)", fontweight="bold")
    axes[1].set_xlabel("Ukuran Masukan (n lagu)")
    axes[1].set_ylabel("Waktu Eksekusi Rata-rata (ms)")
    axes[1].grid(True, linestyle="--", alpha=0.4)
    axes[1].legend()

    plt.tight_layout()
    nama_gambar = "grafik_perbandingan_quickselect.png"
    plt.savefig(nama_gambar, dpi=200)
    print(f"[INFO] Grafik disimpan ke '{nama_gambar}' dan ditampilkan...")
    plt.show()


def tampilkan_grafik_variasi_k(hasil_variasi_k):
    """Menampilkan dan menyimpan grafik perbandingan variasi nilai k vs Full Sorting."""
    if not hasil_variasi_k:
        print("[INFO] Belum ada data uji variasi k untuk divisualisasikan.")
        return

    n_tetap = hasil_variasi_k[0]["n"]
    label_k = [str(d["k"]) for d in hasil_variasi_k]
    posisi_x = list(range(len(label_k)))

    list_iter = [d["iter_ms"] for d in hasil_variasi_k]
    list_rec = [d["rec_ms"] for d in hasil_variasi_k]
    list_sort = [d["sort_ms"] for d in hasil_variasi_k]
    ops_qs = [d["ops_qs"] for d in hasil_variasi_k]
    ops_sort = [d["ops_sort"] for d in hasil_variasi_k]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Grafik 1: Running Time vs Variasi nilai k
    axes[0].plot(posisi_x, list_iter, marker="o", linewidth=2, color="#008080",
                 label="Quickselect Iteratif — Θ(n) [Avg]")
    axes[0].plot(posisi_x, list_rec, marker="s", linewidth=2, linestyle="--", color="#E67E22",
                 label="Quickselect Rekursif — Θ(n) [Avg]")
    axes[0].plot(posisi_x, list_sort, marker="^", linewidth=2, color="#C0392B",
                 label="Full Sorting (Merge Sort) — Θ(n log n)")
    axes[0].set_title(f"Running Time untuk Berbagai Nilai k (n = {n_tetap:,})", fontweight="bold")
    axes[0].set_xlabel("Nilai Peringkat k yang Dicari")
    axes[0].set_ylabel("Waktu Eksekusi Rata-rata (ms)")
    axes[0].set_xticks(posisi_x)
    axes[0].set_xticklabels(label_k, rotation=25)
    axes[0].grid(True, linestyle="--", alpha=0.4)
    axes[0].legend()

    # Grafik 2: Operasi Dasar C(n) vs Variasi nilai k
    axes[1].plot(posisi_x, ops_qs, marker="o", linewidth=2, color="#008080",
                 label="C(n) Quickselect — Θ(n) [Avg]")
    axes[1].plot(posisi_x, ops_sort, marker="^", linewidth=2, color="#C0392B",
                 label="C(n) Full Sorting — Θ(n log n)")
    axes[1].set_title(f"Jumlah Perbandingan C(n) per Nilai k (n = {n_tetap:,})", fontweight="bold")
    axes[1].set_xlabel("Nilai Peringkat k yang Dicari")
    axes[1].set_ylabel("Jumlah Perbandingan C(n)")
    axes[1].set_xticks(posisi_x)
    axes[1].set_xticklabels(label_k, rotation=25)
    axes[1].grid(True, linestyle="--", alpha=0.4)
    axes[1].legend()

    plt.tight_layout()
    nama_gambar = "grafik_variasi_k_vs_fullsort.png"
    plt.savefig(nama_gambar, dpi=200)
    print(f"[INFO] Grafik disimpan ke '{nama_gambar}' dan ditampilkan...")
    plt.show()


def tampilkan_grafik_skenario(hasil_skenario):
    """Menampilkan dan menyimpan grafik skenario Best, Average, dan Worst Case."""
    if not hasil_skenario:
        print("[INFO] Belum ada data uji skenario untuk divisualisasikan.")
        return

    list_n = [d["n"] for d in hasil_skenario]
    best_it = [d["best_it"] for d in hasil_skenario]
    best_rec = [d["best_rec"] for d in hasil_skenario]
    avg_it = [d["avg_it"] for d in hasil_skenario]
    avg_rec = [d["avg_rec"] for d in hasil_skenario]
    worst_it = [d["worst_it"] for d in hasil_skenario]
    worst_rec = [d["worst_rec"] for d in hasil_skenario]

    ops_best = [d["ops_best"] for d in hasil_skenario]
    ops_avg = [d["ops_avg"] for d in hasil_skenario]
    ops_worst = [d["ops_worst"] for d in hasil_skenario]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # Grafik 1: Running Time (ms) Best vs Average vs Worst
    axes[0].plot(list_n, best_it, marker="o", linewidth=2, color="#27AE60", label="Best Case Iteratif — Θ(n)")
    axes[0].plot(list_n, best_rec, marker="o", linewidth=1.5, linestyle=":", color="#1E8449", label="Best Case Rekursif — Θ(n)")
    axes[0].plot(list_n, avg_it, marker="s", linewidth=2, color="#2980B9", label="Average Case Iteratif — Θ(n)")
    axes[0].plot(list_n, avg_rec, marker="s", linewidth=1.5, linestyle=":", color="#1B4F72", label="Average Case Rekursif — Θ(n)")
    axes[0].plot(list_n, worst_it, marker="^", linewidth=2, color="#C0392B", label="Worst Case Iteratif — Θ(n²)")
    axes[0].plot(list_n, worst_rec, marker="^", linewidth=1.5, linestyle="--", color="#E67E22", label="Worst Case Rekursif — Θ(n²)")
    axes[0].set_title("Running Time: Best vs Average vs Worst Case", fontweight="bold")
    axes[0].set_xlabel("Ukuran Masukan (n)")
    axes[0].set_ylabel("Waktu Eksekusi Rata-rata (ms)")
    axes[0].grid(True, linestyle="--", alpha=0.4)
    axes[0].legend(fontsize=8)

    # Grafik 2: Jumlah Operasi Dasar C(n)
    axes[1].plot(list_n, ops_best, marker="o", linewidth=2, color="#27AE60", label="Best Case: C(n) = n")
    axes[1].plot(list_n, ops_avg, marker="s", linewidth=2, color="#2980B9", label="Average Case: C(n) ≈ 2n")
    axes[1].plot(list_n, ops_worst, marker="^", linewidth=2, color="#C0392B", label="Worst Case: C(n) = n(n+1)/2")
    axes[1].set_title("Pertumbuhan Operasi Dasar C(n) per Skenario", fontweight="bold")
    axes[1].set_xlabel("Ukuran Masukan (n)")
    axes[1].set_ylabel("Jumlah Perbandingan C(n)")
    axes[1].grid(True, linestyle="--", alpha=0.4)
    axes[1].legend()

    plt.tight_layout()
    nama_gambar = "grafik_skenario_best_avg_worst.png"
    plt.savefig(nama_gambar, dpi=200)
    print(f"[INFO] Grafik disimpan ke '{nama_gambar}' dan ditampilkan...")
    plt.show()


def menu_utama():
    """Antarmuka utama terminal sesuai Application Requirement Tugas Besar AKA."""
    print("Memuat dataset Spotify...")
    data_lagu = baca_dataset(NAMA_FILE_CSV)
    total_data = len(data_lagu)
    print(f"Berhasil memuat {total_data:,} data lagu dari '{NAMA_FILE_CSV}'.")

    hasil_benchmark_avg = []
    hasil_benchmark_var_k = []
    hasil_benchmark_skenario = []

    while True:
        print("\n" + "=" * 72)
        print("   APLIKASI ANALISIS ALGORITMA QUICKSELECT (SPOTIFY TRACKS DATASET)   ")
        print("=" * 72)
        print("1. Cari Lagu Terpopuler ke-K / Top-K (Iteratif / Rekursif / Full Sort)")
        print("2. Uji Tabel Running Time — Variasi Ukuran Input n (vs Full Sorting)")
        print("3. Uji Tabel Running Time — Variasi Nilai k pada n Tetap (vs Full Sort)")
        print("4. Uji Tabel Skenario — Best Case, Average Case, & Worst Case")
        print("5. Tampilkan Visualisasi Grafik Running Time")
        print("6. Keluar")
        print("-" * 72)

        pilihan = input("Pilih menu (1-6): ").strip()

        if pilihan == "1":
            try:
                n = int(input(f"Masukkan ukuran input n (1 - {total_data}): "))
                if n < 1 or n > total_data:
                    print("[PERINGATAN] Ukuran n di luar jangkauan dataset!")
                    continue

                k = int(input(f"Masukkan peringkat k yang dicari (1 - {n}): "))
                if k < 1 or k > n:
                    print("[PERINGATAN] Nilai k harus antara 1 sampai n!")
                    continue

                print("Pilih metode algoritma:")
                print("  [1] Quickselect Iteratif")
                print("  [2] Quickselect Rekursif")
                print("  [3] Bandingkan Semua (Iteratif vs Rekursif vs Full Sorting)")
                pilih_metode = input("Pilihan metode (1/2/3): ").strip()

                if pilih_metode not in ("1", "2", "3"):
                    print("[PERINGATAN] Pilihan metode tidak valid! Pilih 1, 2, atau 3.")
                    continue

                subset = data_lagu[:n]
                seed_demo = random.randint(1, 100000)

                if pilih_metode in ("1", "3"):
                    c1 = subset.copy()
                    random.seed(seed_demo)
                    t0 = time.perf_counter()
                    lagu_it, ops_it = quickselect_iteratif(c1, k, mode_pivot="acak")
                    dt_it = (time.perf_counter() - t0) * 1000.0
                    print(f"\n[ITERATIF] Lagu ke-{k} dari {n} data:")
                    print(f"  Judul          : {lagu_it['track_name']}")
                    print(f"  Artis          : {lagu_it['artists']}")
                    print(f"  Genre          : {lagu_it['track_genre']}")
                    print(f"  Popularity     : {lagu_it['popularity']}")
                    print(f"  Operasi C(n)   : {ops_it:,} perbandingan")
                    print(f"  Running Time   : {dt_it:.4f} ms")

                if pilih_metode in ("2", "3"):
                    c2 = subset.copy()
                    random.seed(seed_demo)
                    t0 = time.perf_counter()
                    lagu_rec, ops_rec = quickselect_rekursif(c2, k, mode_pivot="acak")
                    dt_rec = (time.perf_counter() - t0) * 1000.0
                    print(f"\n[REKURSIF] Lagu ke-{k} dari {n} data:")
                    print(f"  Judul          : {lagu_rec['track_name']}")
                    print(f"  Artis          : {lagu_rec['artists']}")
                    print(f"  Genre          : {lagu_rec['track_genre']}")
                    print(f"  Popularity     : {lagu_rec['popularity']}")
                    print(f"  Operasi C(n)   : {ops_rec:,} perbandingan")
                    print(f"  Running Time   : {dt_rec:.4f} ms")

                if pilih_metode == "3":
                    c3 = subset.copy()
                    t0 = time.perf_counter()
                    lagu_fs, ops_fs = full_sorting_baseline(c3, k)
                    dt_fs = (time.perf_counter() - t0) * 1000.0
                    print(f"\n[FULL SORTING — MERGE SORT] Lagu ke-{k} dari {n} data:")
                    print(f"  Judul          : {lagu_fs['track_name']}")
                    print(f"  Artis          : {lagu_fs['artists']}")
                    print(f"  Genre          : {lagu_fs['track_genre']}")
                    print(f"  Popularity     : {lagu_fs['popularity']}")
                    print(f"  Operasi C(n)   : {ops_fs:,} perbandingan")
                    print(f"  Running Time   : {dt_fs:.4f} ms")

                tampil_top = input(f"\nTampilkan kandidat Top-{k} lagu terpopuler tanpa full sorting? (y/n): ").strip().lower()
                if tampil_top == "y":
                    metode_top = "rekursif" if pilih_metode == "2" else "iteratif"
                    top_list = dapatkan_top_k(subset, k, metode_top, seed=seed_demo)
                    batas_tampil = min(k, 20)
                    print(f"\n--- DAFTAR TOP-{k} LAGU TERPOPULER ({metode_top.upper()}, MENAMPILKAN {batas_tampil} TERATAS) ---")
                    for idx, item in enumerate(top_list[:batas_tampil], start=1):
                        print(f"{idx:>2}. [{item['popularity']:>3}] {item['track_name']} - {item['artists']}")
                    if k > batas_tampil:
                        print(f"    ... dan {k - batas_tampil:,} lagu lainnya di dalam kandidat Top-{k}.")

            except ValueError:
                print("[ERROR] Masukkan angka bulat yang valid!")

        elif pilihan == "2":
            print("\nPilih mode ukuran input n (Average Case - Dataset Spotify):")
            print("  [1] Preset Standar (n = 10, 50, 100, 500, 1000, 2500, 5000, 10000, 25000, 50000)")
            print("  [2] Input Kustom (pisahkan dengan koma, misal: 10, 100, 1000, 5000)")
            mode_n = input("Pilihan (1/2): ").strip()

            if mode_n == "1":
                daftar_n = [10, 50, 100, 500, 1000, 2500, 5000, 10000, 25000, 50000]
            elif mode_n == "2":
                try:
                    raw_n = input(f"Masukkan daftar ukuran n (1 - {total_data}): ")
                    daftar_n_mentah = [int(x.strip()) for x in raw_n.split(",") if x.strip()]
                    daftar_n = sorted(set(x for x in daftar_n_mentah if 1 <= x <= total_data))
                    if not daftar_n:
                        print(f"[PERINGATAN] Tidak ada nilai n yang valid (harus 1 sampai {total_data})!")
                        continue
                except ValueError:
                    print("[ERROR] Format daftar ukuran tidak valid!")
                    continue
            else:
                print("[PERINGATAN] Pilihan mode tidak valid!")
                continue

            hasil_benchmark_avg = jalankan_benchmark_average(data_lagu, daftar_n, jumlah_percobaan=10)

        elif pilihan == "3":
            print("\nPilih mode pengujian variasi nilai k (pada n tetap):")
            print("  [1] Preset Standar (n = 50000; k = 1, 10, 50, 100, 1000, 5000, 25000, 50000)")
            print("  [2] Input Kustom (tentukan sendiri n dan daftar k)")
            mode_k = input("Pilihan (1/2): ").strip()

            if mode_k == "1":
                n_tetap = min(50000, total_data)
                daftar_k = [k for k in [1, 10, 50, 100, 1000, 5000, 25000, 50000] if k <= n_tetap]
            elif mode_k == "2":
                try:
                    n_tetap = int(input(f"Masukkan ukuran dataset n tetap (1 - {total_data}): "))
                    if n_tetap < 1 or n_tetap > total_data:
                        print("[PERINGATAN] Ukuran n di luar jangkauan dataset!")
                        continue
                    raw_k = input(f"Masukkan daftar nilai k (pisahkan koma, 1 - {n_tetap}): ")
                    daftar_k_mentah = [int(x.strip()) for x in raw_k.split(",") if x.strip()]
                    daftar_k = sorted(set(x for x in daftar_k_mentah if 1 <= x <= n_tetap))
                    if not daftar_k:
                        print(f"[PERINGATAN] Tidak ada nilai k yang valid (harus 1 sampai {n_tetap})!")
                        continue
                except ValueError:
                    print("[ERROR] Format angka tidak valid!")
                    continue
            else:
                print("[PERINGATAN] Pilihan mode tidak valid!")
                continue

            hasil_benchmark_var_k = jalankan_benchmark_variasi_k(data_lagu, n_tetap, daftar_k, jumlah_percobaan=10)

        elif pilihan == "4":
            print("\nPilih mode ukuran input n (Uji Best, Average, & Worst Case):")
            print("  [1] Preset Aman (n = 10, 50, 100, 200, 400, 600, 800, 1000)")
            print("  [2] Input Kustom (disarankan maks n = 1500 agar aman dari stack overflow rekursif)")
            mode_s = input("Pilihan (1/2): ").strip()

            if mode_s == "1":
                daftar_n_skenario = [10, 50, 100, 200, 400, 600, 800, 1000]
            elif mode_s == "2":
                try:
                    raw_n = input("Masukkan daftar ukuran n (misal: 10, 100, 500, 1000): ")
                    daftar_n_mentah = [int(x.strip()) for x in raw_n.split(",") if x.strip()]
                    daftar_n_skenario = sorted(set(x for x in daftar_n_mentah if 1 <= x <= 2000))
                    if not daftar_n_skenario:
                        print("[PERINGATAN] Masukkan nilai n antara 1 sampai 2000!")
                        continue
                except ValueError:
                    print("[ERROR] Format daftar ukuran tidak valid!")
                    continue
            else:
                print("[PERINGATAN] Pilihan mode tidak valid!")
                continue

            hasil_benchmark_skenario = jalankan_benchmark_skenario(daftar_n_skenario, jumlah_percobaan=5)

        elif pilihan == "5":
            print("\nPilih grafik yang ingin ditampilkan:")
            print("  [1] Grafik Variasi Ukuran n (Iteratif vs Rekursif & vs Full Sort)")
            print("  [2] Grafik Variasi Nilai k pada n Tetap (Quickselect vs Full Sort)")
            print("  [3] Grafik Skenario Best, Average, & Worst Case (Waktu & Operasi C(n))")
            pilih_grafik = input("Pilihan grafik (1/2/3): ").strip()

            if pilih_grafik == "1":
                if not hasil_benchmark_avg:
                    print("[INFO] Menjalankan benchmark variasi n preset terlebih dahulu...")
                    daftar_n = [10, 50, 100, 500, 1000, 2500, 5000, 10000, 25000, 50000]
                    hasil_benchmark_avg = jalankan_benchmark_average(data_lagu, daftar_n, jumlah_percobaan=10)
                tampilkan_grafik_average(hasil_benchmark_avg)
            elif pilih_grafik == "2":
                if not hasil_benchmark_var_k:
                    print("[INFO] Menjalankan benchmark variasi k preset terlebih dahulu...")
                    n_tetap = min(50000, total_data)
                    daftar_k = [k for k in [1, 10, 50, 100, 1000, 5000, 25000, 50000] if k <= n_tetap]
                    hasil_benchmark_var_k = jalankan_benchmark_variasi_k(data_lagu, n_tetap, daftar_k, jumlah_percobaan=10)
                tampilkan_grafik_variasi_k(hasil_benchmark_var_k)
            elif pilih_grafik == "3":
                if not hasil_benchmark_skenario:
                    print("[INFO] Menjalankan uji skenario Best/Avg/Worst preset terlebih dahulu...")
                    daftar_n_skenario = [10, 50, 100, 200, 400, 600, 800, 1000]
                    hasil_benchmark_skenario = jalankan_benchmark_skenario(daftar_n_skenario, jumlah_percobaan=5)
                tampilkan_grafik_skenario(hasil_benchmark_skenario)
            else:
                print("[PERINGATAN] Pilihan grafik tidak valid!")

        elif pilihan == "6":
            print("Terima kasih! Program selesai.")
            break
        else:
            print("[PERINGATAN] Pilihan menu tidak tersedia.")


if __name__ == "__main__":
    menu_utama()
