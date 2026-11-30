from iclr2027.trends import topic_counts, trend_rows, wilson
from topic_trends import T


def test_wilson():
    assert wilson(5, 10) == [23.66, 76.34] and wilson(0, 10)[0] == 0.0


def test_trend_rows_lift_and_flags():
    rag = 'we propose a retrieval-augmented generation method'
    target = [rag] * 30 + ['x'] * 70          # 30%
    r27 = [rag] * 100 + ['x'] * 900           # 10%
    r26 = [rag] * 5 + ['x'] * 995             # 0.5%
    row = next(r for r in trend_rows(target, r27, r26) if r['topic'] == 'RAG')
    assert (row['n_t'], row['n_r27'], row['n_r26']) == (30, 100, 5)
    assert row['lift'] == 3.0 and row['growth'] == 20.0
    assert row['small_lift'] is False and row['small_growth'] is True


def test_topic_counts_aligned_with_T():
    assert len(topic_counts(['a CLINICAL study'])) == len(T)
    assert topic_counts(['a CLINICAL study'])[list(T).index('Medical / clinical')] == 1
