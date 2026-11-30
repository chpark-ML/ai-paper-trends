import json
import pathlib
import re

import site_index

ROOT = pathlib.Path(__file__).resolve().parents[1]


def paths():
    return [p['path'] for g in site_index.GROUPS for p in g['pages']]


def test_every_listed_page_exists():
    assert paths() and all((ROOT / p).is_file() for p in paths())
    assert len(paths()) == len(set(paths()))


def test_index_lists_every_readme_page():
    readme = (ROOT / 'README.md').read_text()
    linked = set(re.findall(r'https://chpark-ml\.github\.io/ai-paper-trends/([\w/]+\.html)', readme))
    assert linked == set(paths())


def test_render_links_every_page_and_embeds_safe_json():
    page = site_index.render()
    for p in paths():
        assert f'href="#{p}"' in page and f'data-path="{p}"' in page
    data = page.split('const PAGES = ')[1].split(';\n')[0]
    assert '<' not in data and [x['path'] for x in json.loads(data)] == paths()
    assert '{{' not in page


def test_render_escapes_text(monkeypatch):
    monkeypatch.setattr(site_index, 'GROUPS', [dict(name='<g>', note='n', pages=[dict(path='a.html', title='<b>T</b>', desc='d & e')])])
    page = site_index.render()
    assert '<b>T</b>' not in page and '&lt;b&gt;T&lt;/b&gt;' in page and 'd &amp; e' in page


def test_committed_index_is_current():
    assert (ROOT / 'index.html').read_text() == site_index.render()
