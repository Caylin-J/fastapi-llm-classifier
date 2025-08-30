from app.config.loader import get_settings

def test_config_loads():
    s = get_settings()
    assert "imdb_sentiment" in s.tasks
    assert s.tasks["imdb_sentiment"].labels == ["negative", "positive"]
