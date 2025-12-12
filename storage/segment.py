import struct

class SegmentFile:
    """
    A segment file:
    - 'rb'   = read-only mode
    - 'ab'   = append-write mode
    """

    def __init__(self, path, mode="rb"):
        self.path = path
        self.file = open(path, mode)

    # -----------------------------
    # Utility constructors
    # -----------------------------

    @staticmethod
    def open_for_read(path):
        return SegmentFile(path, "rb")

    @staticmethod
    def open_for_append(path):
        return SegmentFile(path, "ab")

    # -----------------------------

    def size(self):
        """Returns the size of the segment in bytes."""
        self.file.seek(0, 2)
        return self.file.tell()

    def append(self, key: bytes, value: bytes) -> int:
        """Writes an entry and returns its offset."""
        self.file.seek(0, 2)
        offset = self.file.tell()

        self.file.write(struct.pack(">I", len(key)))
        self.file.write(key)

        self.file.write(struct.pack(">I", len(value)))
        self.file.write(value)

        self.file.flush()
        return offset

    def read_at(self, offset: int):
        """Reads an entry at a given offset."""
        self.file.seek(offset)

        raw = self.file.read(4)
        if len(raw) < 4:
            raise ValueError("Invalid offset (partial key).")
        key_len = struct.unpack(">I", raw)[0]

        key = self.file.read(key_len)
        if len(key) < key_len:
            raise ValueError("Truncated key.")

        raw = self.file.read(4)
        if len(raw) < 4:
            raise ValueError("Invalid offset (partial value).")
        val_len = struct.unpack(">I", raw)[0]

        value = self.file.read(val_len)
        if len(value) < val_len:
            raise ValueError("Truncated value.")

        return key, value

    def close(self):
        if not self.file.closed:
            self.file.close()
