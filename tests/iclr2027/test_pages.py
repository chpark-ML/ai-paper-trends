from iclr2027.branchmap import render


def fixture(title='A $\\alpha$ <b>RAG</b> & co', author='Jane Doe'):
    rows = {'p1': dict(id='p1', title=title, abstract='x', rating='4;4;3', status='Active', author=author, aff='Acme Univ')}
    labels = {'p1': dict(id='p1', cats=['rag'], rag_sub='method', opd_type=None, opd_setting='', summary_ko='요약')}
    tree = dict(summary_ko='흐름', insight_ko='통찰', unplaced=[], branches=[dict(name_ko='갈래', shift_ko='a → b', problem_ko='p',
                subs=[dict(name_ko='세부', desc_ko='d', papers=['p1'])])])
    return tree, rows, labels


def test_card_escapes_html():
    html = render('rag', *fixture())
    assert '<b>RAG</b>' not in html and '&lt;b&gt;RAG&lt;/b&gt;' in html and 'α' in html and '$' not in html.split('<body')[1]


def test_no_author_in_page():
    html = render('rag', *fixture())
    assert 'Jane Doe' not in html and 'Acme Univ' not in html


def test_links_and_score():
    html = render('rag', *fixture())
    assert 'https://openreview.net/forum?id=p1' in html and '평균 3.67' in html and '최고 점수' in html
    assert '{{' not in html and 'neurips.cc' not in html



def test_titles_say_submissions():
    from iclr2027.branchmap import PAGES
    html = render('rag', *fixture())
    assert '제출' in html.split('<title>')[1].split('</title>')[0]
    assert all('제출' in cfg['title'] for cfg in PAGES.values())
