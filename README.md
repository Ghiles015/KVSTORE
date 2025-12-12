Final
Key-Value Store Project: Bitcask & LSM-Tree Implementation Project Overview

This project implements two modern Key-Value storage engines inspired by real-world systems:

Bitcask (used by Riak)

LSM-tree (used by LevelDB, RocksDB, Cassandra, HBase)

The goals of the project are:

Understand log-structured storage systems

Implement write-heavy Key-Value stores

Compare the performance of Bitcask and LSM-tree

Visualize benchmark results

The project supports:

- Writing and reading key-value pairs
- Deletions using tombstones
- Segment/SSTable compaction
- Performance benchmarks
- Comparison between Bitcask and LSM-tree

 Project Structure
kvstore/
│
├── benchmarks/
│   ├── benchmark_bitcask.py
│   ├── benchmark_lsm.py
│   ├── benchmark_compare.py
│   └── graphs/
│       ├── benchmark_bitcask.png
│       ├── benchmark_lsm.png
│       └── benchmark_compare.png
│
├── storage/            # Bitcask engine
│   ├── kvstore.py
│   ├── log.py
│   ├── index.py
│   ├── segment.py
│   ├── segments.py
│   ├── compaction.py
│   └── __init__.py
│
├── lsm/                # LSM-tree engine
│   ├── lsm_kvstore.py
│   ├── memtable.py
│   ├── sstable.py
│   ├── wal.py
│   ├── compaction.py
│   └── __init__.py
│
├── test.py             # Bitcask tests
├── test_lsm.py         # LSM-tree tests
└── README.md

 1. Bitcask — How It Works

Bitcask is a log-structured Key-Value engine based on:

- Append-only log files

Every write appends data to the end of a log file.

- In-memory index

Maps:

key → (segment_file, offset)

- Segment rotation

When a log file grows too large, a new segment is created.

- Compaction

Old segments are merged into a single compacted file keeping only the latest value of each key.

- Advantages

Extremely fast writes

Simple in-memory index

Log-structured and efficient

- Limitations

Requires index to fit in RAM

Reads require random disk access

 2. LSM-tree — How It Works

LSM-tree uses multiple levels of sorted immutable files:

- Memtable (in-memory)

Stores writes until full, then flushed.

- WAL (Write-Ahead Log)

Ensures crash recovery.

- SSTables (immutable sorted files)

Written sequentially when the memtable is flushed.

- Compaction

Merges SSTables and removes overwritten or deleted entries.

- Advantages

Very fast writes

Optimized for sequential disk access

Used in modern NoSQL databases (RocksDB, Cassandra)

- Limitations

Reads can be slower (multiple SSTables)

Compaction is expensive

 3. Running the Tests
- Run Bitcask Tests
python test.py

- Run LSM-tree Tests
python test_lsm.py

 4. Running Benchmarks

Benchmark scripts are in the benchmarks/ folder.

- Bitcask benchmark
python benchmarks/benchmark_bitcask.py


Output image:

benchmarks/graphs/benchmark_bitcask.png

- LSM-tree benchmark
python benchmarks/benchmark_lsm.py


Output image:

benchmarks/graphs/benchmark_lsm.png

- Bitcask vs LSM comparison
python benchmarks/benchmark_compare.py


Output image:

benchmarks/graphs/benchmark_compare.png

 5. Benchmark Results (Summary)

Based on typical workload patterns:

 Bitcask

Faster GET operations

Good for read-heavy workloads

Simple and predictable performance

 LSM-tree

Faster PUT operations

Better for write-heavy and large-scale data

Efficient due to sequential writes

 After compaction

LSM-tree read performance improves significantly.

 6. Usage Example
Bitcask
from storage.kvstore import KeyValueStore

db = KeyValueStore("data")
db.put("name", "Alice")
print(db.get("name"))
db.delete("name")

LSM-tree
from lsm.lsm_kvstore import LSMKeyValueStore

db = LSMKeyValueStore("lsm_data", memtable_size=3)
db.put("x", "42")
print(db.get("x"))

 7. Cleaning Data Folders
rm -rf data/*
rm -rf lsm_data/*


Or run a cleanup script if provided.

 8. Author & Academic Context

Project developed for the course:

Storage System Architecture – 2024/2025
Student: [Your Name]
Supervisor: [Professor Name]

 9. Conclusion

This project demonstrates two fundamental storage models used in modern NoSQL systems.

Bitcask is ideal for fast reads

LSM-tree is ideal for high write throughput

The choice depends on the system workload

The benchmarks confirm the real-world performance characteristics of these engines.