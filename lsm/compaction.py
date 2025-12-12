from .sstable import TOMBSTONE_B

def merge_sstables(t1, t2, output):
    out = open(output, "wb")

    i = 0
    j = 0

    while i < len(t1.index) or j < len(t2.index):

        k1 = t1.index[i][0] if i < len(t1.index) else None
        k2 = t2.index[j][0] if j < len(t2.index) else None

        if k2 is None or (k1 is not None and k1 < k2):
            key = k1
            val = t1.get(k1)
            i += 1
        elif k1 is None or (k2 is not None and k2 < k1):
            key = k2
            val = t2.get(k2)
            j += 1
        else:
            key = k1
            val = t2.get(k2)
            i += 1
            j += 1

        if val is None:
            continue

        kb = key.encode()
        vb = val.encode()

        out.write(len(kb).to_bytes(4, "big") + kb)
        out.write(len(vb).to_bytes(4, "big") + vb)

    out.close()
