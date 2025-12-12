from storage.kvstore import KeyValueStore
import os
import shutil

# Clean the data directory
if os.path.exists("data"):
    shutil.rmtree("data")
os.makedirs("data", exist_ok=True)

print("=== TEST BITCASK ===")

db = KeyValueStore("data")

# Test PUT
db.put("name", "Alice")
db.put("city", "Paris")
db.put("age", "22")
print("PUT ok")

# Test GET
print("name =", db.get("name"))   # Alice
print("city =", db.get("city"))   # Paris
print("age  =", db.get("age"))    # 22

# Update
db.put("name", "Bob")
print("name after update =", db.get("name"))  # Bob

# Delete
db.delete("city")
print("city after delete =", db.get("city"))  # None

# Force compaction
db.compact()
print("Compaction completed.")

# Verify again
print("name =", db.get("name"))
print("city =", db.get("city"))
print("age =", db.get("age"))

print("=== END TEST BITCASK ===")
