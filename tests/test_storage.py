import os, tempfile
from bot.storage.db import init, record, list_apps, daily_count, bump_daily

def test_storage(tmp_path, monkeypatch):
    monkeypatch.setenv("JOBOT_DB", str(tmp_path/"t.db"))
    init()
    record("linkedin","u1","Title","Co","applied")
    assert len(list_apps())==1
    bump_daily("linkedin")
    assert daily_count("linkedin")==1
