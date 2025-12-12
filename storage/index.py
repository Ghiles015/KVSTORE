class KeyIndex:
    """
    In-memory index: maps key (bytes) -> offset (int)
    """

    def __init__(self):
        self.map = {}  # dict: bytes -> int

    def set(self, key: bytes, offset: int):
        """
        Stores the latest offset of a key.
        """
        self.map[key] = offset

    def get(self, key: bytes):
        """
        Returns the offset if the key exists, otherwise None.
        """
        return self.map.get(key, None)

    def delete(self, key: bytes):
        """
        Marks a key as deleted (symbolically).
        The offset to the tombstone will be removed.
        """
        if key in self.map:
            del self.map[key]
