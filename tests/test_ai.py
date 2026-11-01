from bot.ai.screening import match_score
def test_match():
    s = match_score("python developer flask", "python flask developer needed")
    assert s>0
