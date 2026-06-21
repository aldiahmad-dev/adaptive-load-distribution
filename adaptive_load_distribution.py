"""
================================================================================
 ADAPTIVE LOAD DISTRIBUTION FOR DISTRIBUTED EMBEDDED SENSOR NODES
 (Static Weighted Distribution + AI-based Adaptive Predictor)
================================================================================
Mata Kuliah : IFB 206 Komputasi Paralel
Project     : CuffnCode - Embedded Control and AI Fest
Author      : Individual submission

--------------------------------------------------------------------------------
LATAR BELAKANG / CASE STUDY
--------------------------------------------------------------------------------
Bayangkan sebuah sistem embedded terdiri dari beberapa NODE (microcontroller /
edge device) yang bertugas memproses data sensor secara PARALEL, misalnya pada
sebuah smart-agriculture system atau swarm robotics. Setiap node memiliki
kapasitas komputasi (clock speed / processing power) yang berbeda-beda.

Untuk menghindari satu node menjadi bottleneck (sementara node lain idle),
sistem ini menggunakan dua mekanisme:

1. STATIC WEIGHTED DISTRIBUTION
   Pembagian tugas (sensor-data chunks) ke setiap node dilakukan secara
   proporsional terhadap kapasitas node tersebut, ditentukan SEBELUM proses
   berjalan (offline decision).

2. AI-BASED ADAPTIVE PREDICTOR (lapisan "AI" / kontrol cerdas)
   Sebuah predictor sederhana berbasis Exponential Moving Average (EMA)
   "mempelajari" pola load history setiap node lalu menyesuaikan bobot
   (weight) distribusi pada siklus berikutnya, mensimulasikan bagaimana
   sebuah embedded controller dapat beradaptasi terhadap perubahan kondisi
   node (misalnya node menjadi lambat karena suhu/baterai/noise sensor).

Sistem ini mendemonstrasikan PARALLEL COMPUTING (multiprocessing nyata
menggunakan Python's multiprocessing.Pool) yang dikombinasikan dengan kontrol
adaptif bergaya embedded/AI-control system.
================================================================================
"""

import time
import random
import multiprocessing as mp


# ------------------------------------------------------------------------
# 1) NODE SIMULATION
# ------------------------------------------------------------------------
class EmbeddedNode:
    """
    TASK: Merepresentasikan satu embedded node (mis. ESP32 / Arduino-class
    device) dengan kapasitas pemrosesan yang berubah seiring waktu,
    mensimulasikan kondisi nyata seperti node yang mengalami throttling
    akibat overheating/baterai melemah setelah dipakai beberapa cycle.
    """

    def __init__(self, node_id, base_speed, degrade_rate=0.0):
        self.node_id = node_id
        self.base_speed = base_speed
        self.degrade_rate = degrade_rate  # penurunan speed per cycle
        self.cycle_count = 0

    def current_speed(self):
        """
        Kapasitas aktual saat ini menurun bertahap sebesar degrade_rate
        setiap cycle (mensimulasikan throttling), ditambah noise kecil.
        """
        self.cycle_count += 1
        degraded = self.base_speed - (self.degrade_rate * self.cycle_count)
        noise = random.uniform(-0.05, 0.05)
        return max(0.1, degraded + noise)


def process_chunk(args):
    """
    TASK: Fungsi yang benar-benar dijalankan secara PARALEL di setiap process.

    Mensimulasikan pekerjaan nyata (misalnya filtering sinyal sensor) dengan
    cara melakukan komputasi dummy sebanyak `workload` unit, dibagi dengan
    kecepatan node tersebut -> menghasilkan waktu proses (detik simulasi).
    """
    node_id, workload, speed = args
    # waktu proses disimulasikan, bukan benar-benar sleep lama agar demo cepat
    simulated_time = workload / speed
    time.sleep(min(simulated_time, 0.05))  # dipersingkat untuk keperluan demo/video
    return {
        "node_id": node_id,
        "workload": round(workload, 2),
        "speed": round(speed, 3),
        "completion_time": round(simulated_time, 4),
    }


# ------------------------------------------------------------------------
# 2) STATIC WEIGHTED DISTRIBUTION (dasar dari tugas sebelumnya)
# ------------------------------------------------------------------------
def static_weighted_distribution(total_workload, speeds):
    """
    TASK: Membagi total workload ke setiap node secara proporsional
    terhadap kapasitas (speed) masing-masing node.

        load_i = total_workload * (speed_i / total_speed)
    """
    total_speed = sum(speeds)
    return [total_workload * (s / total_speed) for s in speeds]


# ------------------------------------------------------------------------
# 3) AI-BASED ADAPTIVE PREDICTOR (Exponential Moving Average)
# ------------------------------------------------------------------------
class AdaptivePredictor:
    """
    TASK: Lapisan kontrol cerdas (lightweight "AI") yang memperbarui estimasi
    kapasitas tiap node berdasarkan riwayat completion time aktual.

    Menggunakan Exponential Moving Average (EMA):
        estimate_new = alpha * observed + (1 - alpha) * estimate_old

    Predictor inilah yang membuat sistem ADAPTIF/DYNAMIC: bobot distribusi
    pada cycle berikutnya disesuaikan otomatis berdasarkan performa nyata,
    bukan hanya berdasarkan kapasitas statis di awal.
    """

    def __init__(self, num_nodes, init_speeds, alpha=0.4):
        self.alpha = alpha
        self.estimates = list(init_speeds)

    def update(self, observed_speeds):
        for i, observed in enumerate(observed_speeds):
            self.estimates[i] = (
                self.alpha * observed + (1 - self.alpha) * self.estimates[i]
            )

    def get_estimates(self):
        return list(self.estimates)


# ------------------------------------------------------------------------
# 4) MAIN SIMULATION LOOP (Parallel execution per cycle)
# ------------------------------------------------------------------------
def run_cycle(nodes, predictor, total_workload, pool):
    """
    TASK: Menjalankan satu siklus pemrosesan data sensor secara paralel:
        1. Ambil estimasi kapasitas terbaru dari predictor (AI layer)
        2. Hitung distribusi beban (static weighted distribution)
        3. Jalankan seluruh node secara PARALEL menggunakan multiprocessing
        4. Catat completion time aktual setiap node
        5. Update predictor (AI layer belajar dari hasil aktual)
    """
    estimates = predictor.get_estimates()
    loads = static_weighted_distribution(total_workload, estimates)

    actual_speeds = [node.current_speed() for node in nodes]
    tasks = [
        (node.node_id, load, speed)
        for node, load, speed in zip(nodes, loads, actual_speeds)
    ]

    results = pool.map(process_chunk, tasks)

    predictor.update(actual_speeds)

    return results


def print_cycle_report(cycle_num, results):
    times = [r["completion_time"] for r in results]
    imbalance = max(times) - min(times)
    print(f"\n--- Cycle {cycle_num} ---")
    print(f"{'Node':<8}{'Load':<12}{'Speed':<10}{'CompletionTime':<16}")
    for r in results:
        print(f"N{r['node_id']:<7}{r['workload']:<12}{r['speed']:<10}{r['completion_time']:<16}")
    print(f"Imbalance cycle ini: {imbalance:.4f}  "
          f"({'IDEAL/seimbang' if imbalance < 0.05 else 'masih menyesuaikan'})")


def main():
    NUM_NODES = 4
    TOTAL_WORKLOAD = 200          # unit kerja per cycle (mis. jumlah sample sensor)
    NUM_CYCLES = 6                # jumlah siklus pemrosesan data (real-time loop)

    print("=" * 70)
    print(" ADAPTIVE PARALLEL LOAD DISTRIBUTION - EMBEDDED SENSOR NODES")
    print(" (CuffnCode Project - Komputasi Paralel)")
    print("=" * 70)

    random.seed(7)
    base_speeds = [3.2, 1.4, 2.3, 1.9]
    # Node 0 mengalami degradasi performa bertahap (mis. overheating),
    # node lain relatif stabil -> skenario realistis pada embedded system.
    degrade_rates = [0.25, 0.0, 0.0, 0.0]
    nodes = [
        EmbeddedNode(i, s, d) for i, (s, d) in enumerate(zip(base_speeds, degrade_rates))
    ]

    print(f"\nJumlah node embedded     : {NUM_NODES}")
    print(f"Kapasitas dasar tiap node : {base_speeds}")
    print(f"Workload per cycle        : {TOTAL_WORKLOAD} unit")
    print(f"Jumlah cycle simulasi     : {NUM_CYCLES}\n")

    predictor = AdaptivePredictor(NUM_NODES, base_speeds, alpha=0.6)

    all_cycle_results = []
    with mp.Pool(processes=NUM_NODES) as pool:
        for cycle in range(1, NUM_CYCLES + 1):
            results = run_cycle(nodes, predictor, TOTAL_WORKLOAD, pool)
            print_cycle_report(cycle, results)
            all_cycle_results.append(results)

    adaptive_imbalances = [
        max(r["completion_time"] for r in res) - min(r["completion_time"] for r in res)
        for res in all_cycle_results
    ]

    # --------------------------------------------------------------
    # BASELINE PEMBANDING: distribusi STATIC TANPA adaptasi (bobot
    # tetap memakai base_speeds awal terus, tidak pernah di-update)
    # --------------------------------------------------------------
    print("\n" + "=" * 70)
    print(" BASELINE: Static Distribution TANPA Adaptive Predictor")
    print("=" * 70)

    random.seed(7)  # reset seed agar noise yang dialami node identik -> adil
    nodes_static = [
        EmbeddedNode(i, s, d) for i, (s, d) in enumerate(zip(base_speeds, degrade_rates))
    ]
    static_imbalances = []
    with mp.Pool(processes=NUM_NODES) as pool:
        for cycle in range(1, NUM_CYCLES + 1):
            loads = static_weighted_distribution(TOTAL_WORKLOAD, base_speeds)
            actual_speeds = [node.current_speed() for node in nodes_static]
            tasks = [
                (node.node_id, load, speed)
                for node, load, speed in zip(nodes_static, loads, actual_speeds)
            ]
            results = pool.map(process_chunk, tasks)
            times = [r["completion_time"] for r in results]
            imbalance = max(times) - min(times)
            static_imbalances.append(imbalance)
            print(f"Cycle {cycle}: imbalance (static, no-adapt) = {imbalance:.4f}")

    print("\n" + "=" * 70)
    print(" RINGKASAN PERBANDINGAN")
    print("=" * 70)
    avg_adaptive = sum(adaptive_imbalances) / len(adaptive_imbalances)
    avg_static = sum(static_imbalances) / len(static_imbalances)
    print(f"Rata-rata imbalance (Adaptive Predictor) : {avg_adaptive:.4f}")
    print(f"Rata-rata imbalance (Static, no adapt)    : {avg_static:.4f}")

    print("\nKesimpulan:")
    print(f"- Rata-rata imbalance (Adaptive Predictor) = {avg_adaptive:.4f}")
    print(f"- Rata-rata imbalance (Static, no adapt)    = {avg_static:.4f}")
    print(f"- Pada skema STATIC, imbalance terus MEMBESAR setiap cycle karena")
    print(f"  node 0 mengalami penurunan performa (throttling) namun bobot")
    print(f"  distribusinya tidak pernah disesuaikan.")
    print(f"- Pada skema ADAPTIVE, predictor (EMA) mendeteksi penurunan performa")
    print(f"  node 0 dari completion time aktualnya, lalu MENGURANGI beban yang")
    print(f"  diberikan ke node tersebut pada cycle berikutnya, sehingga imbalance")
    print(f"  jauh lebih terkendali dibanding skema static.")
    print("- Seluruh node tetap diproses secara PARALEL pada setiap cycle melalui")
    print("  Python multiprocessing.Pool, sesuai konsep komputasi paralel.")


if __name__ == "__main__":
    main()
