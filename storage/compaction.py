import os
from .segment import SegmentFile

TOMBSTONE = b"__DELETE__"

class Compactor:

    def __init__(self, directory):
        self.dir = directory

    def compact(self, segments, output_name="compacted.log"):
        kv = {}

        # Read all segments
        for seg in segments:
            path = os.path.join(self.dir, seg)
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
                        kv.pop(key, None)
                    else:
                        kv[key] = value

                    offset = f.tell()

        # Write to data/compacted.log
        compacted_path = os.path.join(self.dir, output_name)
        compacted = SegmentFile.open_for_append(compacted_path)

        index = {}

        for key, value in kv.items():
            off = compacted.append(key, value)
            index[key] = (output_name, off)

        compacted.close()
        return index
