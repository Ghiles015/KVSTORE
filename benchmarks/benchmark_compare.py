import time
import os
import sys
import shutil
import matplotlib.pyplot as plt

# Allows importing storage and lsm modules from the project root (/kvstore)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from storage.kvstore import KeyValueStore      # Bitcask
from lsm.lsm_kvstore import LSMKeyValueStore   # LSM-tree


def fresh_env():
    """Reset both data/ and lsm_data/ folders."""
    if os.path.exists("data"):
        shutil.rmtree("data")
    if os.path.exists("lsm_data"):
        shutil.rmtree("lsm_data")

    os.makedirs("data", exist_ok=True)
    os.makedirs("lsm_data", exist_ok=True)


def time_operation(func, n):
    """Measure the execution time of a benchmark function."""
    start = time.time()
    func(n)
    return time.time() - start


# ==== BITCASK TESTS ======================================================

def bitcask_put(n):
    """Run n PUT operations using Bitcask."""
    db = KeyValueStore("data")
    for i in range(n):
        db.put(f"k{i}", f"v{i}")


def bitcask_get(n):
    """Run n GET operations using Bitcask."""
    db = KeyValueStore("data")
    for i in range(n):
        db.put(f"k{i}", f"v{i}")
    for i in range(n):
        db.get(f"k{i}")


# ==== LSM TREE TESTS =====================================================

def lsm_put(n):
    """Run n PUT operations using LSM-tree."""
    db = LSMKeyValueStore("lsm_data", memtable_size=1000)
    for i in range(n):
        db.put(f"k{i}", f"v{i}")


def lsm_get(n):
    """Run n GET operations using LSM-tree."""
    db = LSMKeyValueStore("lsm_data", memtable_size=1000)
    for i in range(n):
        db.put(f"k{i}", f"v{i}")
    for i in range(n):
        db.get(f"k{i}")


# ==== MAIN BENCHMARK ======================================================

sizes = [1000, 2000, 5000, 10000]

bit_put_t = []
bit_get_t = []

lsm_put_t = []
lsm_get_t = []

for n in sizes:
    print(f"\n===== {n} operations =====")

    fresh_env()
    t = time_operation(bitcask_put, n)
    print(f"Bitcask PUT: {t:.4f} sec")
    bit_put_t.append(t)

    fresh_env()
    t = time_operation(bitcask_get, n)
    print(f"Bitcask GET: {t:.4f} sec")
    bit_get_t.append(t)

    fresh_env()
    t = time_operation(lsm_put, n)
    print(f"LSM PUT: {t:.4f} sec")
    lsm_put_t.append(t)

    fresh_env()
    t = time_operation(lsm_get, n)
    print(f"LSM GET: {t:.4f} sec")
    lsm_get_t.append(t)


# ==== GRAPH ============================================================

plt.figure(figsize=(10, 6))

plt.plot(sizes, bit_put_t, marker="o", label="Bitcask PUT")
plt.plot(sizes, bit_get_t, marker="o", label="Bitcask GET")
plt.plot(sizes, lsm_put_t, marker="o", label="LSM PUT")
plt.plot(sizes, lsm_get_t, marker="o", label="LSM GET")

plt.xlabel("Number of operations")
plt.ylabel("Time (s)")
plt.title("Comparative Benchmark: Bitcask vs LSM-tree")
plt.legend()
plt.grid(True)

# Automatic creation of the graphics folder
# Correct save path inside benchmarks/graphs/
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPH_DIR = os.path.join(BASE_DIR, "graphs")
os.makedirs(GRAPH_DIR, exist_ok=True)

plt.savefig(os.path.join(GRAPH_DIR, "benchmark_compare.png"), dpi=200)

plt.show()

print("\nGenerated graph: graphs/benchmark_compare.png")
