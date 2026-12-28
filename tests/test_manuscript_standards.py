import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
PRIM = ROOT / 'skills/primitives'
WRITING = PRIM / 'research-writing'
PANEL = PRIM / 'research-review/scripts/check_review.py'
SETUP = WRITING / 'scripts/setup_manuscript.py'
SPECS = json.loads((WRITING / 'references/manuscripts.json').read_text())


def run(script, *args, code=0):
    p = subprocess.run([sys.executable, script, *args], text=True, capture_output=True)
    assert p.returncode == code, p.stderr + p.stdout
    if code != 2:
        return json.loads(p.stdout)


@pytest.mark.parametrize('key', SPECS)
def test_scoped_template_and_conflict(tmp_path, key):
    out = tmp_path / 'v1'
    profile = SPECS[key]
    args = [profile['module'], '--profile', key, '--create', out]
    report = run(SETUP, *args)
    assert report['sources'][0].startswith('https://') and report['venue_verified'] is False
    assert (out/'main.tex').read_bytes() == (WRITING/'assets'/f'{key}.tex').read_bytes()
    assert 'SOURCE_DATE_EPOCH' in (out/'build.sh').read_text()
    (out/'refs.bib').write_text('preserved')
    run(SETUP, *args, code=2)
    assert (out/'refs.bib').read_text() == 'preserved'


def test_stage_and_discipline():
    script = PRIM/'research-workspace-contract/scripts/compose_study.py'
    args = ['--module','finance-social-science','--module','computing-engineering','--destination']
    assert run(script,*args,'paper')['stages']['writing']['manuscript']['draft_default']=='academic'
    assert 'manuscript' not in run(script,*args,'plan')['stages']['writing']
    run(SETUP,'education-psychology','--profile','finance-review',code=2)
    run(SETUP,'unknown',code=2)


def test_recheck_needs_render_response_and_all_repairs(tmp_path):
    def new(name, body):
        p = tmp_path/name
        p.write_text(body if isinstance(body,str) else json.dumps(body))
        return p
    def sha(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()
    a,b,pdf,reply = [new(key,key) for key in ('base','target','%PDF-test','reply')]
    delta = new('delta',dict(base=dict(sha256=sha(a)),target=dict(sha256=sha(b)),status='changed'))
    names = ['evidence','theory','contribution','identification','execution','measurement']
    axes = {name:dict(verdict='pass', locator='p.1',evidence='table') for name in names}
    prev = new('first',dict(target_sha256=sha(a),reviewer='other', axes={**axes,
        'measurement':dict(verdict='minor-revision',id='M1',owner='writer',retest='counts',
                           locator='p.2', evidence='weights')}))
    row = dict(target_sha256=sha(b),reviewer='other',pdf_sha256=sha(pdf),axes=axes,
               packet_sha256=sha(delta),response_sha256=sha(reply),resolved=[])
    def check(code):
        return run(PANEL,'--base',a,'--previous',prev,'--author','writer','--target',b,
                   '--packet',delta,'--pdf',pdf,'--response',reply,new('second',row),code=code)
    pending = check(3)
    assert pending['unreconciled']==['M1']
    prior_check = new('saved',pending)
    c = new('third','revised again')
    delta2 = new('delta2',dict(base=dict(sha256=sha(b)),target=dict(sha256=sha(c)),status='changed'))
    final = dict(row, target_sha256=sha(c),packet_sha256=sha(delta2))

    def third(code):
        return run(PANEL,'--base',b,'--previous',tmp_path/'second','--author','writer',
                   '--target',c,'--packet',delta2,'--pdf',pdf,'--response',reply,
                   '--previous-packet',delta,'--previous-check',prior_check,
                   new('third-review',final),code=code)

    assert third(3)['unreconciled']==['M1']
    final['resolved']=[dict(id='M1',locator='p.3',evidence='denominators match')]
    assert third(0)['previous_check_sha256']==sha(prior_check)
    row['resolved']=[dict(id='M1',locator='p.2',evidence='counts agree')]
    assert check(0)['closure_checked']
    third(2)  # stored check still points to the earlier second-round record
    row['resolved']*=2
    check(2)
    row['resolved'].pop()
    reply.write_text('different')
    check(2)
    row['response_sha256']=sha(reply)
    pdf.write_text('%PDF-other')
    check(2)


def test_restricted_coverage(tmp_path):
    path=tmp_path/'passes.json'
    checks=[dict(kind=k,seed=s,query='second',date='2026-01-01',source='db',locator='log',
                 status='checked',new=[],screened=1) for k,s in
            [('backward','P'),('forward','P'),('reformulated','')]]
    limits=[dict(source='db2',query='third',locator='L2',reason='403',impact='missing candidate')]
    path.write_text(json.dumps(dict(scope='test',initial_query='first',seeds=['P'],passes=checks,
                                    access_limits=limits)))
    report=run(PRIM/'literature-landscape/scripts/check_coverage.py',path)
    assert report['bounded_saturation'] and not report['novelty_verified']
    assert report['coverage']=='restricted' and report['external_limits']==limits


def test_render_checks_real_pages_and_rebuild(tmp_path):
    import pymupdf

    script = WRITING / 'scripts/check_manuscript.py'
    pdf = tmp_path / 'paper.pdf'
    other = tmp_path / 'revision.pdf'
    with pymupdf.open() as doc:
        doc.new_page(width=612, height=792).insert_text((80, 110), 'Abstract', fontsize=12)
        body = doc.new_page(width=612, height=792)
        for y in (100, 124, 148):
            body.insert_text((80, y), 'A long line with enough text to measure the spacing on this page.', fontsize=12)
        doc.save(pdf)
        doc[0].insert_text((80, 210), '1 研究問題與文獻', fontname='china-t', fontsize=12)
        doc.set_metadata({'author': 'Named author'})
        doc.save(other)
    report = run(script, 'finance-review', pdf, '--rebuilt', pdf)
    assert report['comparison']['bytes'] and report['median_leading_pt'] == 24
    assert not report['venue_verified']
    revised = run(script, 'finance-review', other, '--rebuilt', pdf, code=3)
    assert not revised['comparison']['pixels_100dpi']
    assert {'body-on-abstract-page', 'author-metadata', 'rebuild-content'} <= set(revised['findings'])
    broken = tmp_path / 'broken.pdf'
    broken.write_bytes(b'invalid')
    run(script, 'finance-review', broken, code=2)


def test_ieee_column_geometry(tmp_path):
    import pymupdf

    script = WRITING / 'scripts/check_manuscript.py'
    with pymupdf.open() as doc:
        page = doc.new_page(width=612, height=792)
        for x in (50, 320):
            for y in (80, 92, 104):
                page.insert_text((x, y), 'Index Terms and a sample of column text.', fontsize=10)
            path = tmp_path / f'{x}.pdf'
            doc.save(path)
    flag = 'two-columns-or-insufficient-sample'
    assert flag in run(script, 'engineering-ieee', tmp_path / '50.pdf', code=3)['findings']
    assert not run(script, 'engineering-ieee', path)['findings']


def test_table_display_and_unambiguous_mapping(tmp_path):
    script = WRITING / 'scripts/check_table_values.py'
    tex = tmp_path / 'main.tex'
    ledger = tmp_path / 'cells.json'
    values = [('5439/200', 2, 1, 2), ('0.27260519', 3, 1, 3), ('1.35519', 3, 2, 3), ('-1.025', 4, 1, 2)]
    rows = [dict(prefix='Control &', value=v, column=c, item=i, places=p, evidence='table 1')
            for v, c, i, p in values]
    ledger.write_text(json.dumps(rows))
    line = r'Control & 27.19 & $[0.272,1.355]$ & -1.03 \\'
    tex.write_text(line)
    assert run(script, tex, ledger, code=3)['discrepancies'] == 2
    tex.write_text(line.replace('27.19', '27.20').replace('0.272', '0.273'))
    assert run(script, tex, ledger)['discrepancies'] == 0
    for invalid in (line+'\n'+line, line.replace('27.19', '1,234'), line.replace('Control', 'Wrong')):
        tex.write_text(invalid)
        run(script, tex, ledger, code=2)
    tex.write_text(line)
    ledger.write_text(json.dumps(rows * 2))
    run(script, tex, ledger, code=2)
