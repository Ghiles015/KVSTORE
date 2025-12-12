import time
import os
import sys
import shutil
import matplotlib.pyplot as plt
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from storage.kvstore import KeyValueStore


def fresh_env():
    """Reset the data/ folder."""
    if os.path.exists("data"):
        shutil.rmtree("data")
    os.makedirs("data")


def time_op(func, n):
    """Measure the execution time of a function."""
    start = time.time()
    func(n)
    return time.time() - start


# =============== BENCH FUNCTIONS =========================

def bitcask_put(n):
    db = KeyValueStore("data")
    for i in range(n):
        db.put(f"k{i}", f"v{i}")


def bitcask_get(n):
    db = KeyValueStore("data")
    for i in range(n):
        db.put(f"k{i}", f"v{i}")
    for i in range(n):
        db.get(f"k{i}")


def bitcask_delete(n):
    db = KeyValueStore("data")
    for i in range(n):
        db.put(f"k{i}", f"v{i}")
    for i in range(n):
        db.delete(f"k{i}")


def bitcask_get_after_compact(n):
    db = KeyValueStore("data")
    for i in range(n):
        db.put(f"k{i}", f"v{i}")

    db.compact()   # segment merge

    for i in range(n):
        db.get(f"k{i}")


# ================ MAIN BENCH =============================

sizes = [1000, 2000, 5000, 10000]

put_times = []
get_times = []
delete_times = []
get_after_comp_times = []

for n in sizes:
    print(f"\n===== Bitcask Benchmark: {n} operations =====")

    fresh_env()
    t = time_op(bitcask_put, n)
    print(f"PUT          : {t:.4f} sec")
    put_times.append(t)

    fresh_env()
    t = time_op(bitcask_get, n)
    print(f"GET          : {t:.4f} sec")
    get_times.append(t)

    fresh_env()
    t = time_op(bitcask_delete, n)
    print(f"DELETE       : {t:.4f} sec")
    delete_times.append(t)

    fresh_env()
    t = time_op(bitcask_get_after_compact, n)
    print(f"GET (compact): {t:.4f} sec")
    get_after_comp_times.append(t)


# ================== GRAPH RESULTS =========================

plt.figure(figsize=(10, 6))

plt.plot(sizes, put_times, marker="o", label="Bitcask PUT")
plt.plot(sizes, get_times, marker="o", label="Bitcask GET")
plt.plot(sizes, delete_times, marker="o", label="Bitcask DELETE")
plt.plot(sizes, get_after_comp_times, marker="o", label="Bitcask GET after compaction")

plt.xlabel("Number of operations")
plt.ylabel("Time (s)")
plt.title("Bitcask Benchmark")
plt.legend()
plt.grid(True)

# Automatic creation of the graphs folder
# Correct saving path inside benchmarks/graphs/
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPH_DIR = os.path.join(BASE_DIR, "graphs")
os.makedirs(GRAPH_DIR, exist_ok=True)

plt.savefig(os.path.join(GRAPH_DIR, "benchmark_bitcask.png"), dpi=200)

plt.show()

print("\nGenerated graph: graphs/benchmark_bitcask.png")
