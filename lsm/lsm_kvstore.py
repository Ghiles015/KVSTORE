import os
from .wal import WAL
from .memtable import MemTable, TOMBSTONE
from .sstable import SSTable, TOMBSTONE_B
from .compaction import merge_sstables

class LSMKeyValueStore:
    def __init__(self, directory="lsm_data", memtable_size=3):
        self.dir = directory
        os.makedirs(directory, exist_ok=True)

        self.wal = WAL(os.path.join(directory, "wal.log"))
        self.memtable = MemTable(memtable_size)
        self.sstables = []

    def put(self, key, value):
        self.wal.append(key, value)
        self.memtable.put(key, value)

        if self.memtable.is_full():
            self._flush_memtable()

    def get(self, key):
        v = self.memtable.get(key)

        if v is TOMBSTONE:
            return None

        if v is not None:
            return v

        for st in reversed(self.sstables):
            v = st.get(key)
            if v is not None:
                return v

        return None

    def delete(self, key):
        self.wal.append(key, None)
        self.memtable.delete(key)

    def _flush_memtable(self):
        items = self.memtable.flush()
        fname = f"sstable_{len(self.sstables)}.db"
        path = os.path.join(self.dir, fname)

        with open(path, "wb") as f:
            for key, val in items:

                kb = key.encode()

                if val is TOMBSTONE:
                    vb = TOMBSTONE_B
                else:
                    vb = val.encode()

                f.write(len(kb).to_bytes(4, "big") + kb)
                f.write(len(vb).to_bytes(4, "big") + vb)

        self.sstables.append(SSTable(path))

    def compact(self):
        if len(self.sstables) < 2:
            print("Not enough SSTables to compact.")
            return

        t1 = self.sstables.pop(0)
        t2 = self.sstables.pop(0)

        out_path = os.path.join(self.dir, "compacted.db")
        merge_sstables(t1, t2, out_path)

        os.remove(t1.path)
        os.remove(t2.path)

        self.sstables.append(SSTable(out_path))
