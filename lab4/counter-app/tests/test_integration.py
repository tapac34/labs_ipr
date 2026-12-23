import main


def make_client(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA_FILE", tmp_path / "counter.txt")
    return main.app.test_client()


def test_increment_and_read(monkeypatch, tmp_path):
    client = make_client(monkeypatch, tmp_path)

    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["count"] == 1

    response = client.get("/count")
    assert response.status_code == 200
    assert response.get_json()["count"] == 1


def test_multiple_increments_persist(monkeypatch, tmp_path):
    client = make_client(monkeypatch, tmp_path)

    client.get("/")
    client.get("/")
    client.get("/")

    response = client.get("/count")
    assert response.get_json()["count"] == 3


def test_count_does_not_change_value(monkeypatch, tmp_path):
    client = make_client(monkeypatch, tmp_path)

    client.get("/")
    client.get("/count")
    client.get("/count")

    response = client.get("/count")
    assert response.get_json()["count"] == 1
