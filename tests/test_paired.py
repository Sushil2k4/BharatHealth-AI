import pytest
from eval.paired import metrics
from eval.translation import verify, roman


def test_two_relevant():
    m = metrics(["d", "c", "b", "a", "e"], {"c", "a"})
    assert m["r1"] == 0 and m["p3"] == pytest.approx(1 / 3)
    assert m["r3"] == 0.5 and m["hit3"] == 1 and m["mrr5"] == 0.5
    assert 0 < m["ndcg3"] < m["ndcg5"] < 1
    with pytest.raises(ValueError):
        metrics(["a"], set())


def test_lock_and_mixed_script(tmp_path):
    f = tmp_path / "m"
    assert not verify(f, "bad")
    f.write_bytes(b"changed")
    assert not verify(f, "bad")
    assert roman("TB nahi hai") == "TB नहीं है"
