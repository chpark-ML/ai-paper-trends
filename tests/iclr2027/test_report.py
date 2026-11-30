def test_fill_missing_key_fails():
    import pytest
    from iclr2027.report import fill
    assert fill('RAG ×{rag_lift}', {'rag_lift': 1.4}) == 'RAG ×1.4'
    with pytest.raises(KeyError):
        fill('{nope}', {})
