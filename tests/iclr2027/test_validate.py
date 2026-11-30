from iclr2027.validate import members, validate_interest, validate_subtopics, validate_summaries, validate_tree
from iclr2027.workfiles import candidate_reasons


def test_regexes_copied_verbatim():
    src = open('scripts/candidates.py').read()
    mine = open('scripts/iclr2027/workfiles.py').read()
    for name in ('MED', 'LLM', 'RET'):
        line = next(l for l in src.splitlines() if l.startswith(f'{name} = re.compile'))
        assert line in mine


def test_candidate_reasons():
    assert candidate_reasons('Clinical LLM agents for patients') == ['med_llm']
    assert candidate_reasons('patient outcome prediction from EHR') == []      # medical but no LLM term
    assert 'rag' in candidate_reasons('retrieval-augmented generation')
    assert candidate_reasons('On-Policy Distillation of reasoning') == ['opd']


def TREE(papers, unplaced=()):
    return dict(summary_ko='s', insight_ko='i', unplaced=[dict(id=u, reason='r') for u in unplaced],
                branches=[dict(name_ko='b', shift_ko='a → b', problem_ko='p', subs=[dict(name_ko='s', desc_ko='d', papers=list(papers))])])


def test_tree_ok():
    assert validate_tree(TREE(['a', 'b'], ['c']), {'a', 'b', 'c'}) == []


def test_tree_duplicate_id():
    assert any('a' in e for e in validate_tree(TREE(['a', 'a', 'b']), {'a', 'b'}))


def test_tree_missing_and_foreign():
    errs = validate_tree(TREE(['a', 'z']), {'a', 'b'})
    assert any('b' in e for e in errs) and any('z' in e for e in errs)


def test_tree_missing_keys_and_reason():
    t = TREE(['a'], ['b']); del t['insight_ko']; t['unplaced'][0]['reason'] = ''
    errs = validate_tree(t, {'a', 'b'})
    assert any('insight_ko' in e for e in errs) and any('reason' in e for e in errs)


def rec(i, cats=(), rag_sub=None, opd_type=None, opd_setting='', summary_ko='요약'):
    return dict(id=i, cats=list(cats), rag_sub=rag_sub, opd_type=opd_type, opd_setting=opd_setting, summary_ko=summary_ko)


def test_interest_rules():
    assert validate_interest([rec('a', ['rag'], 'method'), rec('b')], {'a', 'b'}) == []
    assert validate_interest([rec('a', ['rag'])], {'a'})                                  # rag without rag_sub
    assert validate_interest([rec('a', ['medical_qa'], 'method')], {'a'})                 # rag_sub without rag
    assert validate_interest([rec('a', ['nope'])], {'a'})                                 # unknown category
    assert validate_interest([rec('a', opd_type='self')], {'a'})                          # opd without setting
    assert validate_interest([rec('a', ['medical_qa'], summary_ko='')], {'a'})            # positive without summary
    assert validate_interest([rec('a')], {'a', 'b'})                                      # candidate b not judged
    assert validate_interest([rec('a'), rec('a')], {'a'})                                 # judged twice


def test_members_medical_rag_in_both():
    recs = [rec('a', ['medical_rag', 'rag'], 'method'), rec('b', ['medical_qa']), rec('c', opd_type='both', opd_setting='LLM')]
    assert members(recs, 'medical_llm') == ['a', 'b'] and members(recs, 'rag') == ['a'] and members(recs, 'opsd') == ['c']


def test_subtopics_rules():
    vocab = {'X': ['T1', 'Other']}
    area_of = {'a': 'X', 'b': 'X'}
    assert validate_subtopics(vocab, {'a': ['T1'], 'b': ['T1', 'Other']}, area_of) == []
    assert validate_subtopics(vocab, {'a': ['T9']}, area_of)                              # unknown tag and missing b
    assert validate_subtopics({'X': ['T1']}, {'a': ['T1'], 'b': ['T1']}, area_of)         # vocab without Other
    assert validate_subtopics(vocab, {'a': ['T1', 'Other', 'T1'], 'b': ['T1']}, area_of)  # three tags


def test_summaries_rules():
    assert validate_summaries([dict(id='a', summary_ko='요약')], {'a'}) == []
    assert validate_summaries([dict(id='a', summary_ko='')], {'a'})
    assert validate_summaries([], {'a'})
