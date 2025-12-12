import time
import os
import sys
import shutil
import matplotlib.pyplot as plt

# Allows correct import of the lsm module from the benchmarks directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lsm.lsm_kvstore import LSMKeyValueStore


def fresh_env():
    """Reset the lsm_data/ folder."""
    if os.path.exists("lsm_data"):
        shutil.rmtree("lsm_data")
    os.makedirs("lsm_data", exist_ok=True)


def time_op(func, n):
    """Measure the execution time of a function."""
    start = time.time()
    func(n)
    return time.time() - start


# =============== BENCH FUNCTIONS =========================

def lsm_put(n):
    """Run n PUT operations using the LSM-tree."""
    db = LSMKeyValueStore("lsm_data", memtable_size=1000)
    for i in range(n):
        db.put(f"k{i}", f"v{i}")


def lsm_get(n):
    """Run n GET operations using the LSM-tree."""
    db = LSMKeyValueStore("lsm_data", memtable_size=1000)
    for i in range(n):
        db.put(f"k{i}", f"v{i}")
    for i in range(n):
        db.get(f"k{i}")


def lsm_delete(n):
    """Run n DELETE operations using the LSM-tree."""
    db = LSMKeyValueStore("lsm_data", memtable_size=1000)
    for i in range(n):
        db.put(f"k{i}", f"v{i}")
    for i in range(n):
        db.delete(f"k{i}")


def lsm_get_after_compaction(n):
    """Run n GET operations after forcing a compaction."""
    db = LSMKeyValueStore("lsm_data", memtable_size=500)
    for i in range(n):
        db.put(f"k{i}", f"v{i}")

    # compaction
    db.compact()

    for i in range(n):
        db.get(f"k{i}")


# ================ MAIN BENCH =============================

sizes = [1000, 2000, 5000, 10000]

put_times = []
get_times = []
delete_times = []
get_after_comp_times = []

for n in sizes:
    print(f"\n===== LSM-tree Benchmark: {n} operations =====")

    fresh_env()
    t = time_op(lsm_put, n)
    print(f"PUT          : {t:.4f} sec")
    put_times.append(t)

    fresh_env()
    t = time_op(lsm_get, n)
    print(f"GET          : {t:.4f} sec")
    get_times.append(t)

    fresh_env()
    t = time_op(lsm_delete, n)
    print(f"DELETE       : {t:.4f} sec")
    delete_times.append(t)

    fresh_env()
    t = time_op(lsm_get_after_compaction, n)
    print(f"GET (compact): {t:.4f} sec")
    get_after_comp_times.append(t)


# ================== GRAPH RESULTS =========================

plt.figure(figsize=(10, 6))

plt.plot(sizes, put_times, marker="o", label="LSM PUT")
plt.plot(sizes, get_times, marker="o", label="LSM GET")
plt.plot(sizes, delete_times, marker="o", label="LSM DELETE")
plt.plot(sizes, get_after_comp_times, marker="o", label="LSM GET after compaction")

plt.xlabel("Number of operations")
plt.ylabel("Time (s)")
plt.title("LSM-tree Benchmark")
plt.legend()
plt.grid(True)

# Automatically create the graphs folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPH_DIR = os.path.join(BASE_DIR, "graphs")
os.makedirs(GRAPH_DIR, exist_ok=True)

plt.savefig(os.path.join(GRAPH_DIR, "benchmark_lsm.png"), dpi=200)
plt.show()

print("\nGenerated graph: graphs/benchmark_lsm.png")
