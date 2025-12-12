import os
import shutil
from lsm.lsm_kvstore import LSMKeyValueStore

def fresh_env():
    """Deletes and recreates the lsm_data/ directory."""
    if os.path.exists("lsm_data"):
        shutil.rmtree("lsm_data")
    os.makedirs("lsm_data", exist_ok=True)


print("=== TEST LSM-TREE ===")
fresh_env()

# Creates an LSMTree with a small memtable to force flushing
db = LSMKeyValueStore(directory="lsm_data", memtable_size=3)

print("\n--- Test PUT + GET ---")
db.put("name", "Alice")
db.put("city", "Paris")
db.put("age", "22")

# The memtable should flush here
db.put("job", "Engineer")

print("name =", db.get("name"))
print("city =", db.get("city"))
print("age  =", db.get("age"))
print("job  =", db.get("job"))


print("\n--- Test UPDATE ---")
db.put("name", "Bob")  # update in memtable
print("name =", db.get("name"))


print("\n--- Test DELETE ---")
db.delete("city")
print("city =", db.get("city"))  # should be None


print("\n--- FORCE FLUSH ---")
db.put("test1", "A")
db.put("test2", "B")
db.put("test3", "C")  # flush again (memtable size = 3)

print("lsm_data directory:", os.listdir("lsm_data"))


print("\n--- Test COMPACTION ---")
db.compact()
print("SSTables after compaction:", os.listdir("lsm_data"))


print("\n--- Final GET tests ---")
print("name =", db.get("name"))
print("city =", db.get("city"))      # should still be None
print("age  =", db.get("age"))
print("job  =", db.get("job"))
print("test1 =", db.get("test1"))
print("test3 =", db.get("test3"))

print("\n=== END OF TEST ===")
