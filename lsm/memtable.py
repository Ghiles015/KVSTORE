TOMBSTONE = object()

class MemTable:
    def __init__(self, max_size=1000):
        self.table = {}       # key → value or TOMBSTONE
        self.max_size = max_size

    def put(self, key, value):
        self.table[key] = value

    def get(self, key):
        return self.table.get(key, None)

    def delete(self, key):
        self.table[key] = TOMBSTONE

    def is_full(self):
        return len(self.table) >= self.max_size

    def flush(self):
        items = sorted(self.table.items())
        self.table.clear()
        return items
