import os
from storage.segments import SegmentManager
from storage.index import KeyIndex
from storage.compaction import Compactor
from storage.segment import SegmentFile

TOMBSTONE = b"__DELETE__"

class KeyValueStore:

    def __init__(self, directory="data", max_segment_size=1024*1024):
        self.manager = SegmentManager(directory, max_segment_size)
        self.index = KeyIndex()
        self._rebuild_index()

    # ------------------------
    # Startup index rebuilding
    # ------------------------

    def _rebuild_index(self):
        for seg in self.manager.get_segments():
            path = os.path.join(self.manager.dir, seg)
            offset = 0

            with open(path, "rb") as f:
                while True:
                    raw = f.read(4)
                    if not raw:
                        break

                    key_len = int.from_bytes(raw, "big")
                    key = f.read(key_len)

                    val_len = int.from_bytes(f.read(4), "big")
                    value = f.read(val_len)

                    if value == TOMBSTONE:
                        self.index.delete(key)
                    else:
                        self.index.set(key, (seg, offset))

                    offset = f.tell()

    # ------------------------
    # User API
    # ------------------------

    def put(self, key: str, value: str):
        key_b = key.encode()
        val_b = value.encode()

        seg, off = self.manager.append(key_b, val_b)
        self.index.set(key_b, (seg, off))

        self.manager.rotate_if_needed()

    def get(self, key: str):
        key_b = key.encode()

        pos = self.index.get(key_b)
        if pos is None:
            return None

        seg, offset = pos
        path = os.path.join(self.manager.dir, seg)

        reader = SegmentFile.open_for_read(path)
        _, val = reader.read_at(offset)
        reader.close()

        return val.decode()

    def delete(self, key: str):
        key_b = key.encode()

        seg, off = self.manager.append(key_b, TOMBSTONE)
        self.index.delete(key_b)

        self.manager.rotate_if_needed()

    # ------------------------
    # COMPACTION
    # ------------------------

    def compact(self):
        compactor = Compactor(self.manager.dir)
        segments = self.manager.get_segments()

        # 1. Generate compacted file
        new_index = compactor.compact(segments)

        # 2. Close active segment
        self.manager.active.close()

        # 3. Delete old segments
        for seg in segments:
            os.remove(os.path.join(self.manager.dir, seg))

        # 4. Install the compacted segment (immutable)
        self.manager.segments = ["compacted.log"]

        # 5. Create a new clean active segment
        new_seg = "0001.log"
        self.manager.segments.append(new_seg)
        self.manager.active = SegmentFile.open_for_append(
            os.path.join(self.manager.dir, new_seg)
        )

        # 6. Update the index
        self.index.map = new_index
