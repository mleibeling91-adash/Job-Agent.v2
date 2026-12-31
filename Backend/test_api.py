from fastapi.testclient import TestClient
import db
import main


def test_history_rejects_wrong_or_missing_admin_key(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setenv("ADMIN_KEY", "geheim-test-key")
    db.init_db()

    client = TestClient(main.app)

    res_missing = client.get("/history")
    assert res_missing.status_code in (401, 403)

    res_wrong = client.get("/history", headers={"X-Admin-Key": "falsch"})
    assert res_wrong.status_code in (401, 403)


def test_history_allows_valid_admin_key(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setenv("ADMIN_KEY", "geheim-test-key")
    monkeypatch.setattr(main, "ADMIN_KEY", "geheim-test-key", raising=False)
    db.init_db()

    client = TestClient(main.app)
    res = client.get("/history", headers={"X-Admin-Key": "geheim-test-key"})

    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_guest_rate_limit_blocks_fourth_request(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.init_db()

    ip = "192.168.0.42"
    assert db.check_and_increment_usage(ip) == (True, 2)
    assert db.check_and_increment_usage(ip) == (True, 1)
    assert db.check_and_increment_usage(ip) == (True, 0)
    assert db.check_and_increment_usage(ip) == (False, 0)
