import importlib


def get_repo(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    from jaint_crypt.persistence import repo

    importlib.reload(repo)
    repo.close_db()
    return repo


def test_ensure_db_creates_file(tmp_path, monkeypatch):
    repo = get_repo(tmp_path, monkeypatch)
    conn = repo.ensure_db()
    assert repo.DB_PATH.exists()
    # ensure db_conn yields same connection when passed
    with repo.db_conn(conn) as c:
        c.execute("SELECT 1")


def test_insert_and_recent_and_update(tmp_path, monkeypatch):
    repo = get_repo(tmp_path, monkeypatch)
    repo.insert_rows([
        ("encode", "url", "URL", "input", "output", None, None)
    ])
    row = next(repo.recent(limit=1))
    assert row[5] == "input" and row[6] == "output"
    repo.update_meta(row[0], "name", "tag")
    row2 = next(repo.recent(limit=1))
    assert row2[7] == "name" and row2[8] == "tag"

    conn = repo.ensure_db()
    rows = list(repo.recent(limit=1, conn=conn))
    assert rows


def test_close_db(tmp_path, monkeypatch):
    repo = get_repo(tmp_path, monkeypatch)
    repo.ensure_db()
    repo.close_db()
    assert repo._CONN is None
