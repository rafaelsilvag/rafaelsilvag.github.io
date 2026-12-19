"""Check curriculum totals, generated material links and the current teaching plan."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import subprocess
import hashlib
from datetime import date
from bs4 import BeautifulSoup
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / 'teaching/2027/1/network-services'
data = json.loads((COURSE / 'programa.json').read_text())
assert len(data['topics']) == 8 and len(data['lessons']) == 60
assert sum(l['hours'] for l in data['lessons']) == 72
assert sum(l['hours'] for l in data['lessons'] if l['type'] == 'Teórica') == 26
assert sum(l['hours'] for l in data['lessons'] if l['type'] == 'Prática') == 46
assert [t['title'] for t in data['topics'][1:4]] == [
    'Serviços HTTP e DNS', 'Docker e execução de serviços', 'Docker Compose e integração de serviços']
assert sorted(n for u in data['units'] for n in range(u['start'], u['end'] + 1)) == list(range(1, 61))
assessments = {a['code']: a for a in data['assessments']}
assert assessments['T1']['lessons'] == '32'
assert set(assessments) == {'P1', 'P2', 'P3', 'T1', 'T2'}
assert assessments['P1']['lessons'] == '17 a 18' and 'Compose' not in assessments['P1']['title']
assert sum(a['points'] for a in data['assessments']) == 100
assert all(sum(points for _, points in a['criteria']) == a['points'] for a in data['assessments'])
video_count = 0
for topic in data['topics']:
    assert len(topic['subtopics']) <= 3
    for filename in [topic['presentation'], topic['activity']]:
        page = BeautifulSoup((COURSE / filename).read_text(), 'html.parser')
        assert topic['title'] in page.h1.get_text(), filename
    presentation = BeautifulSoup((COURSE / topic['presentation']).read_text(), 'html.parser')
    assert len(presentation.select('video')) == len(topic.get('videos', []))
    for video in topic.get('videos', []):
        assert (ROOT / 'videos' / video['file']).is_file()
        player = presentation.find('source', src='../../../../videos/' + video['file']).parent
        assert player.has_attr('controls') and player.get('preload') == 'none'
        video_count += 1
assert video_count == 4
for lesson in data['lessons']:
    for filename in [lesson['presentation'], lesson['activity']]:
        assert lesson['title'] in BeautifulSoup((COURSE / filename).read_text(), 'html.parser').h1.get_text()
for filename in ['index.html', 'atividade-topico-01.html', 'atividade-60.html']:
    page = BeautifulSoup((COURSE / filename).read_text(), 'html.parser')
    assert page.find('a', href=data['metadata']['codeRepository']), filename
references = 0
# Authoring templates and unpublished drafts are outside the public site.
public_html = {ROOT / name for name in subprocess.check_output(['git', 'ls-files', '*.html'], cwd=ROOT, text=True).splitlines()}
rc = json.loads((ROOT / 'teaching/2027/1/computer-networks-ii/programa.json').read_text())
public_html.update(ROOT / deck['source'] for deck in rc['presentations'])
assert [deck['number'] for deck in rc['presentations']] == list(range(1, 18)) + [19, 20]
rc_course = ROOT / 'teaching/2027/1/computer-networks-ii'
rc_page = BeautifulSoup((rc_course / 'index.html').read_text(), 'html.parser')
workload_tables = rc_page.select('#carga-horaria .workload-table')
assert len(workload_tables) == 2
for semester, table in enumerate(workload_tables, 1):
    units = [u for u in rc['units'] if u['semester'] == semester]
    assert len(table.select('tbody tr')) == len(units)
    assert [cell.get_text(strip=True) for cell in table.select('tfoot td')] == ['12', '24', '36', '30h']
    assert sum(int(row.select('td')[2].get_text()) for row in table.select('tbody tr')) == 36
assert '60 horas' in rc_page.select_one('#carga-horaria').get_text()
for deck in rc['presentations']:
    original = ROOT / deck['source']
    assert hashlib.sha256(original.read_bytes()).hexdigest() == deck['sourceSha256'], original
    assert (rc_course / unquote(deck['file'])).resolve() == original.resolve()
    assert rc_page.find('a', href=deck['file']), deck['source']
    for font in ['inter-latin.woff2', 'inter-latin-ext.woff2']:
        assert (original.parent / 'assets/vendor/fonts' / font).is_file()
assert sum(u['theoryLessons'] for u in rc['units']) == 24
assert sum(u['practiceLessons'] for u in rc['units']) == 48
assert rc['metadata']['lessonCount'] * rc['metadata']['lessonMinutes'] == rc['metadata']['hours'] * 60 == 3600
for semester in [1, 2]:
    assert sum(u['theoryLessons'] + u['practiceLessons'] for u in rc['units'] if u['semester'] == semester) == 36
rc_pdf = ' '.join(' '.join(p.extract_text().split()) for p in PdfReader(rc_course / 'plano-de-ensino.pdf').pages)
assert 'TOTAL ANUAL' in rc_pdf and '72 aulas' in rc_pdf and '60 horas' in rc_pdf
assert '20h' in rc_pdf and '40h' in rc_pdf and '108' not in rc_pdf
assert 'Cursos Técnicos Integrados' in rc_pdf and 'Inserir logo' not in rc_pdf
# Calendar closures transcribed from the supplied integrated and graduation PDFs.
closed = {'2027-02-08', '2027-02-09', '2027-02-10', '2027-02-11', '2027-02-12',
          '2027-03-25', '2027-03-26', '2027-04-05', '2027-04-21', '2027-05-27',
          '2027-05-28', '2027-06-28', '2027-06-29', '2027-09-06', '2027-09-07',
          '2027-10-11', '2027-10-12', '2027-10-28', '2027-10-29', '2027-11-01',
          '2027-11-02', '2027-11-15'}
for program, semesters, total in [(rc, [1, 2], 50), (data, [1], 100)]:
    assert (ROOT / program['metadata']['calendarSource']).is_file()
    for semester in semesters:
        subset = [a for a in program['assessments'] if a['semester'] == semester]
        assert sorted(a['code'] for a in subset) == ['P1', 'P2', 'P3', 'T1', 'T2']
        assert sum(a['points'] for a in subset) == total
        assert len({a['date'] for a in subset}) == 5
        start, end = ('2027-02-02', '2027-07-01') if semester == 1 else ('2027-07-26', '2027-12-20')
        for a in subset:
            day = date.fromisoformat(a['date'])
            assert start <= a['date'] <= end and day.weekday() < 5 and a['date'] not in closed
            if program is rc:
                assert day.strftime('%d/%m/%Y') in rc_pdf
                assert all(n in [deck['number'] for deck in rc['presentations']] for n in a['presentations'])

for filename in sorted(public_html):
    page = BeautifulSoup(filename.read_text(), 'html.parser')
    ids = [e['id'] for e in page.select('[id]')]
    assert len(ids) == len(set(ids)), filename
    for element in page.select('a[href],link[href],img[src],script[src],source[src]'):
        url = urlsplit(element.get('href', element.get('src')))
        assert 'plano-de-ensino.xlsx' not in url.path, (filename, url.path)
        if url.scheme or url.netloc:
            continue
        target = (filename.parent / unquote(url.path)).resolve() if url.path else filename
        if target.is_dir():
            target /= 'index.html'
        assert target.is_file(), (filename, target)
        if url.fragment:
            assert BeautifulSoup(target.read_text(), 'html.parser').find(id=url.fragment), (filename, url.fragment)
        references += 1
assert not (COURSE / 'plano-de-ensino.xlsx').exists(), 'Somente o PDF deve ser publicado.'
pdf = PdfReader(COURSE / 'plano-de-ensino.pdf')
assert len(pdf.pages) == 4
text = ' '.join(' '.join(p.extract_text().split()) for p in pdf.pages)
assert text.index('Serviços HTTP e DNS') < text.index('Docker e execução de serviços')
assert '3 provas e 2 trabalhos' in text and 'TOTAL' in text
for assessment in data['assessments']:
    assert date.fromisoformat(assessment['date']).strftime('%d/%m/%Y') in text
print(f'OK: INNI 72 aulas / 60h; Serviços de Redes 60 aulas / 72h; avaliações, 19 decks originais e {references} referências locais.')
