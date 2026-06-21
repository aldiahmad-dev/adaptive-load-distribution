# CuffnCode — Adaptive Parallel Load Distribution for Embedded Sensor Nodes

**Mata Kuliah:** IFB 206 Komputasi Paralel — Institut Teknologi Nasional
**Tema:** Student Embedded Control and AI Fest

## Ringkasan Project

Project ini mensimulasikan sebuah sistem **embedded sensor network** (mis. smart-agriculture / swarm robotics) yang terdiri dari beberapa **node** (microcontroller/edge device) yang memproses data sensor secara **paralel** menggunakan Python `multiprocessing`.

Setiap node memiliki kapasitas pemrosesan yang berbeda, dan salah satu node disimulasikan mengalami **penurunan performa bertahap** (throttling), seperti yang terjadi pada perangkat embedded nyata akibat overheating atau baterai melemah.

Project ini membandingkan dua strategi pembagian beban kerja:

1. **Static Weighted Distribution** — bobot pembagian kerja ditentukan sekali di awal berdasarkan kapasitas dasar node, dan tidak pernah berubah.
2. **Adaptive Predictor (AI layer)** — menggunakan *Exponential Moving Average (EMA)* untuk mempelajari performa aktual setiap node dari waktu ke waktu, lalu menyesuaikan bobot distribusi secara otomatis pada setiap cycle — mensimulasikan kontrol cerdas (lightweight AI) pada sistem embedded.

## Hasil

| Skema | Rata-rata Load Imbalance (6 cycle) |
|---|---|
| Static Distribution (no adapt) | 9.84 |
| Adaptive Predictor (EMA) | 4.40 |

![Perbandingan Imbalance](results/imbalance_comparison.png)

Pada skema **static**, imbalance terus membesar setiap cycle (2.22 → 19.24) karena node yang mengalami throttling tetap diberi beban kerja yang sama seperti di awal. Pada skema **adaptive**, predictor mendeteksi penurunan performa node tersebut dari completion time aktualnya, lalu secara otomatis mengurangi beban yang diberikan pada cycle berikutnya — menjaga imbalance jauh lebih terkendali.

## Struktur Repository

```
CuffnCode/
├── src/
│   ├── adaptive_load_distribution.py   # Kode inti simulasi
│   └── visualize_results.py            # Script visualisasi grafik
├── results/
│   └── imbalance_comparison.png        # Grafik hasil perbandingan
├── docs/
│   └── index.md                        # GitHub Pages documentation
└── README.md
```

## Cara Menjalankan

```bash
pip install matplotlib
cd src
python3 adaptive_load_distribution.py   # menjalankan simulasi + laporan teks
python3 visualize_results.py            # menghasilkan grafik perbandingan
```

## Konsep Komputasi Paralel yang Digunakan

- **Parallel execution**: setiap node diproses secara nyata dan bersamaan menggunakan `multiprocessing.Pool`, bukan sekuensial.
- **Static Weighted Distribution**: pembagian beban proporsional terhadap kapasitas node (`load_i = total_workload × speed_i / Σspeed`).
- **Adaptive/Dynamic Distribution**: bobot distribusi diperbarui setiap cycle berdasarkan observasi performa aktual (EMA), mensimulasikan sistem kontrol embedded yang adaptif terhadap kondisi nyata di lapangan.

## Dokumentasi Lengkap

Lihat [GitHub Pages documentation](docs/index.md) untuk penjelasan arsitektur dan diagram alur sistem secara lebih lengkap.
