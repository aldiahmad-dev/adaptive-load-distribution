# CuffnCode
### Adaptive Parallel Load Distribution for Embedded Sensor Nodes

> IFB 206 Komputasi Paralel — Institut Teknologi Nasional
> Student Embedded Control and AI Fest

---

## 1. Latar Belakang

Sistem embedded modern (smart-agriculture, swarm robotics, IoT sensor network) sering terdiri dari banyak **node pemrosesan** (microcontroller / edge device) yang bekerja **paralel** untuk memproses data sensor secara real-time.

Setiap node memiliki kapasitas komputasi yang berbeda, dan kondisinya bisa berubah seiring waktu — misalnya sebuah node menjadi lebih lambat karena overheating, baterai melemah, atau interferensi sinyal. Jika beban kerja dibagi secara **statis** tanpa mempertimbangkan perubahan ini, satu node bisa menjadi bottleneck sementara node lain menganggur, sehingga sistem menjadi tidak efisien.

Project ini membangun simulasi yang membandingkan dua pendekatan pembagian beban kerja pada sistem embedded paralel, dan menambahkan lapisan kontrol cerdas (AI) yang adaptif terhadap kondisi nyata.

## 2. Arsitektur Sistem

```
                ┌─────────────────────────────┐
                │   Adaptive Predictor (AI)    │
                │  Exponential Moving Average  │
                └──────────────┬──────────────┘
                               │ updates weight estimate
                               ▼
   ┌───────────────────────────────────────────────────┐
   │            Static Weighted Distribution            │
   │     load_i = total_workload × (speed_i / Σspeed)   │
   └───────────────────────────┬─────────────────────────┘
                               │ distributes workload
              ┌────────────────┼────────────────┬────────────────┐
              ▼                ▼                ▼                ▼
         ┌─────────┐      ┌─────────┐      ┌─────────┐      ┌─────────┐
         │ Node 0  │      │ Node 1  │      │ Node 2  │      │ Node 3  │
         │(throttle)│      │ (stable)│      │ (stable)│      │ (stable)│
         └────┬────┘      └────┬────┘      └────┬────┘      └────┬────┘
              │                │                │                │
              └────────────────┴────────────────┴────────────────┘
                               │ completion time (actual)
                               ▼
                  feedback to Adaptive Predictor (next cycle)
```

Setiap node dijalankan secara **paralel nyata** menggunakan `multiprocessing.Pool` dari Python — bukan simulasi sekuensial yang dibuat seolah paralel.

## 3. Mekanisme Inti

### 3.1 Static Weighted Distribution

Total beban kerja dibagi proporsional terhadap kapasitas (speed) tiap node:

```
load_i = total_workload × (speed_i / Σ speed)
```

Mekanisme ini ideal **jika** kapasitas node tetap konstan. Namun pada sistem embedded nyata, asumsi ini sering tidak berlaku.

### 3.2 Adaptive Predictor (Lapisan AI)

Predictor menggunakan **Exponential Moving Average (EMA)** untuk memperbarui estimasi kapasitas tiap node berdasarkan completion time aktualnya:

```
estimate_baru = α × observed + (1 - α) × estimate_lama
```

Estimasi baru ini digunakan untuk menghitung ulang distribusi beban pada cycle berikutnya — sistem secara otomatis "belajar" dan menyesuaikan diri terhadap kondisi node yang berubah.

## 4. Skenario Pengujian

- 4 node embedded dengan kapasitas dasar berbeda: `[3.2, 1.4, 2.3, 1.9]`
- Node 0 disimulasikan mengalami **throttling bertahap** (penurunan performa 0.25 per cycle), mensimulasikan overheating
- 6 cycle pemrosesan, masing-masing 200 unit workload (data sensor)
- Dibandingkan: skema **static** (bobot tetap) vs skema **adaptive** (bobot diperbarui tiap cycle)

## 5. Hasil

| Skema | Rata-rata Load Imbalance |
|---|---|
| Static Distribution | 9.84 |
| Adaptive Predictor (EMA) | 4.40 |

![Grafik Perbandingan](../results/imbalance_comparison.png)

Pada skema static, imbalance terus memburuk dari cycle ke cycle (2.22 → 19.24) karena sistem tidak pernah menyesuaikan beban yang diberikan ke node yang melambat. Pada skema adaptive, sistem berhasil menekan pertumbuhan imbalance secara signifikan karena predictor terus memperbarui bobot distribusi berdasarkan kondisi nyata setiap node.

## 6. Kesimpulan

1. Komputasi paralel (multiprocessing) terbukti dapat dikombinasikan dengan lapisan kontrol adaptif berbasis AI sederhana untuk menghasilkan sistem embedded yang lebih tangguh terhadap perubahan kondisi hardware.
2. Static distribution efektif hanya jika kapasitas node bersifat konstan; pada kondisi nyata yang dinamis, pendekatan ini menyebabkan imbalance yang terus membesar.
3. Adaptive predictor berbasis EMA — meski sederhana — cukup efektif untuk membuat sistem belajar dari performa aktual dan menyesuaikan strategi distribusinya secara otomatis.

## 7. Source Code

Source code lengkap tersedia di [`src/`](../src/) folder pada repository ini.

- [`adaptive_load_distribution.py`](../src/adaptive_load_distribution.py) — simulasi inti
- [`visualize_results.py`](../src/visualize_results.py) — visualisasi grafik perbandingan
