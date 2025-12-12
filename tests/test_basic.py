def test_put_get():
    db = KeyValueStore(directory="data_test") # type: ignore
    db.put("a", "1")
    assert db.get("a") == "1"
