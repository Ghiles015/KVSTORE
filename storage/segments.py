import os
from .segment import SegmentFile

class SegmentManager:
    """
    Manages segments:
    - list of segments
    - active segment (append mode)
    """

    def __init__(self, directory="data", max_segment_size=1024*1024):
        self.dir = directory
        self.max_size = max_segment_size

        os.makedirs(directory, exist_ok=True)

        self.segments = self._load_segments()
        self.active = self._open_active_segment()

    def _load_segments(self):
        files = sorted(f for f in os.listdir(self.dir) if f.endswith(".log"))
        return files

    def _open_active_segment(self):
        """Opens the last segment in append mode, or creates one if none exist."""
        if not self.segments:
            filename = "0001.log"
            self.segments.append(filename)
            return SegmentFile.open_for_append(os.path.join(self.dir, filename))

        filename = self.segments[-1]
        return SegmentFile.open_for_append(os.path.join(self.dir, filename))

    def rotate_if_needed(self):
        """Creates a new segment if the active one becomes too large."""
        if self.active.size() >= self.max_size:
            last = int(self.segments[-1].split(".")[0])
            new_filename = f"{last+1:04d}.log"
            self.segments.append(new_filename)
            self.active = SegmentFile.open_for_append(
                os.path.join(self.dir, new_filename)
            )

    def append(self, key, value):
        """Adds an entry to the active segment."""
        offset = self.active.append(key, value)
        return self.segments[-1], offset

    def get_segments(self):
        return list(self.segments)
