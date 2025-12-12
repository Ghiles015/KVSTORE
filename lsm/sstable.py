import struct
import bisect

TOMBSTONE_B = b"__DEL__"

class SSTable:
    def __init__(self, path):
        self.path = path
        self.index = []
        self._build_index()

    def _build_index(self):
        with open(self.path, "rb") as f:
            offset = 0
            while True:
                raw = f.read(4)
                if not raw:
                    break
                klen = int.from_bytes(raw, "big")
                key = f.read(klen).decode()

                vlen = int.from_bytes(f.read(4), "big")
                f.seek(vlen, 1)

                self.index.append((key, offset))
                offset = f.tell()

    def get(self, key):
        i = bisect.bisect_left(self.index, (key, -1))
        if i >= len(self.index) or self.index[i][0] != key:
            return None

        offset = self.index[i][1]

        with open(self.path, "rb") as f:
            f.seek(offset)

            klen = int.from_bytes(f.read(4), "big")
            f.read(klen)

            vlen = int.from_bytes(f.read(4), "big")
            value = f.read(vlen)

        if value == TOMBSTONE_B:
            return None

        return value.decode()
