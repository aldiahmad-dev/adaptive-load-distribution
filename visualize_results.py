"""
Visualisasi perbandingan imbalance: Adaptive Predictor vs Static (no-adapt).
Output: results/imbalance_comparison.png
Dipakai untuk video demonstration (visual yang jelas dalam 20-30 detik).
"""

import random
import multiprocessing as mp
import matplotlib.pyplot as plt
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from adaptive_load_distribution import (
    EmbeddedNode, AdaptivePredictor, static_weighted_distribution,
    process_chunk, run_cycle
)


def main():
    NUM_NODES = 4
    TOTAL_WORKLOAD = 200
    NUM_CYCLES = 6
    base_speeds = [3.2, 1.4, 2.3, 1.9]
    degrade_rates = [0.25, 0.0, 0.0, 0.0]

    # --- Adaptive run ---
    random.seed(7)
    nodes = [EmbeddedNode(i, s, d) for i, (s, d) in enumerate(zip(base_speeds, degrade_rates))]
    predictor = AdaptivePredictor(NUM_NODES, base_speeds, alpha=0.6)
    adaptive_imbalances = []
    with mp.Pool(processes=NUM_NODES) as pool:
        for cycle in range(1, NUM_CYCLES + 1):
            results = run_cycle(nodes, predictor, TOTAL_WORKLOAD, pool)
            times = [r["completion_time"] for r in results]
            adaptive_imbalances.append(max(times) - min(times))

    # --- Static (no-adapt) run ---
    random.seed(7)
    nodes_static = [EmbeddedNode(i, s, d) for i, (s, d) in enumerate(zip(base_speeds, degrade_rates))]
    static_imbalances = []
    with mp.Pool(processes=NUM_NODES) as pool:
        for cycle in range(1, NUM_CYCLES + 1):
            loads = static_weighted_distribution(TOTAL_WORKLOAD, base_speeds)
            actual_speeds = [node.current_speed() for node in nodes_static]
            tasks = [(n.node_id, l, s) for n, l, s in zip(nodes_static, loads, actual_speeds)]
            results = pool.map(process_chunk, tasks)
            times = [r["completion_time"] for r in results]
            static_imbalances.append(max(times) - min(times))

    # --- Plot ---
    cycles = list(range(1, NUM_CYCLES + 1))

    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(cycles, static_imbalances, marker="o", linewidth=2.5,
            color="#d64545", label="Static Distribution (no adapt)")
    ax.plot(cycles, adaptive_imbalances, marker="o", linewidth=2.5,
            color="#2f8f5b", label="Adaptive Predictor (EMA)")

    ax.set_xlabel("Cycle", fontsize=12)
    ax.set_ylabel("Load Imbalance (max - min completion time)", fontsize=12)
    ax.set_title("Adaptive vs Static Load Distribution\nEmbedded Sensor Nodes (Node 0 Throttling)",
                  fontsize=13, fontweight="bold")
    ax.legend(fontsize=11)
    ax.grid(alpha=0.3)
    ax.set_xticks(cycles)

    plt.tight_layout()
    out_dir = os.path.join(os.path.dirname(__file__), "..", "results")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "imbalance_comparison.png")
    plt.savefig(out_path, dpi=150)
    print(f"Saved plot to {out_path}")


if __name__ == "__main__":
    main()
