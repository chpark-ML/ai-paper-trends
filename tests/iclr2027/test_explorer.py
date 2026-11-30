def test_rows_strip_tex_and_no_author():
    from iclr2027.explorer import explorer_rows
    raw = {'p1': dict(id='p1', title='$\\mathcal{O}(n)$ Attention', abstract='a ' * 400, rating='4;4;3', status='Active',
                      primary_area='generative models', author='Jane Doe')}
    d = explorer_rows(['p1'], raw, {'vocab': {'generative models': ['T', 'Other']}, 'labels': {'p1': ['T']}})
    r = d['rows'][0]
    assert '$' not in r[1] and r[2] == '' and r[3].endswith('…') and len(r[3]) <= 421 and r[4] == 0
    assert 'Jane Doe' not in str(d)
    assert r[11] == '4·4·3 (3.67)' and d['subs'][r[7][0]][1] == 'T'



def test_page_embed_survives_script_close():
    from iclr2027.explorer import TEMPLATE, explorer_rows, render_page
    raw = {'p1': dict(id='p1', title='Evil </script><script>alert(1)</script>', abstract='x', rating='3;3;3', status='Active',
                      primary_area='generative models')}
    html = render_page(explorer_rows(['p1'], raw, {'vocab': {'generative models': ['T', 'Other']}, 'labels': {'p1': ['T']}}))
    assert '<script>alert(1)' not in html and html.count('</script>') == TEMPLATE.read_text().count('</script>')
