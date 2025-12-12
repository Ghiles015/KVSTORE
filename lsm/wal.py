class WAL:
    def __init__(self, path):
        self.file = open(path, "ab")

    def append(self, key, value):
        key_b = key.encode()
        if value is None:
            val_b = b"__DEL__"
        else:
            val_b = value.encode()

        self.file.write(len(key_b).to_bytes(4, "big") + key_b)
        self.file.write(len(val_b).to_bytes(4, "big") + val_b)
        self.file.flush()

    def close(self):
        self.file.close()
