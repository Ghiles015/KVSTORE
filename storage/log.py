import struct

class LogFile:
    """
    Append-only log used to store (key, value) pairs.
    Format:
        [4 bytes key length][key]
        [4 bytes value length][value]
    """
    
    def __init__(self, path):
        self.path = path
        # open in append+binary mode
        self.file = open(path, "ab+")
        self.file.seek(0, 0)

    def append(self, key: bytes, value: bytes) -> int:
        """
        Appends an entry at the end of the file.
        Returns the offset where the entry starts.
        """
        self.file.seek(0, 2)  # go to the end
        offset = self.file.tell()

        # write key length
        self.file.write(struct.pack(">I", len(key)))
        self.file.write(key)

        # write value length
        self.file.write(struct.pack(">I", len(value)))
        self.file.write(value)

        self.file.flush()  # ensure data is written

        return offset

    def read_at(self, offset: int) -> (bytes, bytes):  # type: ignore
        """
        Reads the (key, value) entry at a given offset.
        """
        self.file.seek(offset)

        # key length
        key_len = struct.unpack(">I", self.file.read(4))[0]
        key = self.file.read(key_len)

        # value length
        value_len = struct.unpack(">I", self.file.read(4))[0]
        value = self.file.read(value_len)

        return key, value
