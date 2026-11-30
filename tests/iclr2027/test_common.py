import json

import pytest

from iclr2027 import targets
from iclr2027.common import is_reviewed_2026, is_target, is_top, ratings


def R(s, st='Active'):
    return dict(status=st, rating=s)


def test_ratings_parse():
    assert ratings(R('3;3;2')) == [3.0, 3.0, 2.0]
    assert ratings(R('')) == [] and ratings(dict(status='Active', rating=None)) == []
    assert ratings(R('4;-;3')) == [4.0, 3.0]


def test_is_target():
    assert is_target(R('3;3;4'))
    assert not is_target(R('3;3'))            # fewer than 3 reviews
    assert not is_target(R('3;2;4'))          # one reviewer below 3
    assert not is_target(R('4;4;4', 'Withdraw'))


def test_is_target_four_reviews():
    assert is_target(R('3;4;3;3')) and not is_target(R('3;4;3;1'))


def test_is_top_boundary():
    assert is_top(R('4;3;4;3'))               # mean exactly 3.5
    assert not is_top(R('3;3;4'))             # mean 3.33
    assert not is_top(R('4;4;2'))             # not a target


def test_reviewed_2026():
    assert all(is_reviewed_2026(dict(status=s)) for s in ('Reject', 'Poster', 'Oral'))
    assert not is_reviewed_2026(dict(status='Withdraw')) and not is_reviewed_2026(dict(status='ICLR 2026 AIWILD'))


def test_check_targets_mismatch_exits(tmp_path, monkeypatch):
    (tmp_path / 'targets.json').write_text(json.dumps(dict(sha256='x', ids=['a'])))
    monkeypatch.setattr(targets, 'TARGETS', tmp_path / 'targets.json')
    rows = [dict(id='a', status='Active', rating='3;3;3'), dict(id='b', status='Active', rating='4;4;4')]
    with pytest.raises(SystemExit):
        targets.check_targets(rows)
    assert targets.check_targets(rows[:1]) == ['a']


def test_script_json_escapes_markup():
    from iclr2027.common import script_json
    obj = {'t': 'Evil </script><script>alert(1)</script> <!-- x'}
    s = script_json(obj)
    assert '<' not in s and json.loads(s) == obj


def test_load_raw_rejects_unpinned_file(tmp_path, monkeypatch):
    import hashlib
    from iclr2027 import common
    p = tmp_path / 'raw.json'; p.write_text('[]')
    monkeypatch.setitem(common.SNAPSHOTS, 2027, dict(url='', sha256='0' * 64, path=p))
    with pytest.raises(SystemExit):
        common.load_raw(2027)
    monkeypatch.setitem(common.SNAPSHOTS, 2027, dict(url='', sha256=hashlib.sha256(b'[]').hexdigest(), path=p))
    assert common.load_raw(2027) == []
