"""Publish the INNI course page with direct links to the existing Mira deck indexes."""
from pathlib import Path
from html import escape as esc
from datetime import date
from bs4 import BeautifulSoup
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from localize_site import localize_file, build_runtime
ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/'teaching/2027/1/computer-networks-ii'
d=json.loads((COURSE/'programa.json').read_text());m=d['metadata']
def day(value):
 dt=date.fromisoformat(value)
 return dt.strftime('%d/%m/%Y')+' ('+['seg','ter','qua','qui','sex','sáb','dom'][dt.weekday()]+')'
blocks=''
for b in d['blocks']:
 entries=''
 for p in d['presentations']:
  if not b['first']<=p['number']<=b['last']:continue
  assert (ROOT/p['source']).is_file(),p['source']
  entries+=f'''<li><div><h3>{p['number']:02}. {esc(p['title'])}</h3><p>{p['slideCount']} slides · {p['semester']}º semestre</p></div><a class="text-link" href="{esc(p['file'])}" target="_blank" rel="noopener noreferrer">Abrir apresentação ↗</a></li>'''
 blocks+=f'<section class="rc2-block"><h2>{b["number"]:02}. {esc(b["title"])}</h2><ul class="rc2-decks">{entries}</ul></section>'
workload=''
for semester in [1,2]:
 rows=''
 units=[u for u in d['units'] if u['semester']==semester]
 for u in units:
  total=u['theoryLessons']+u['practiceLessons']
  hours,minutes=divmod(total*m['lessonMinutes'],60)
  duration=f'{hours}h{minutes:02}' if minutes else f'{hours}h'
  rows+=f'<tr><th scope="row">{esc(u["title"])}</th><td>{u["theoryLessons"]}</td><td>{u["practiceLessons"]}</td><td>{total}</td><td>{duration}</td></tr>'
 theory=sum(u['theoryLessons'] for u in units);practice=sum(u['practiceLessons'] for u in units)
 assert theory+practice==36
 workload+=f'<h3>{semester}º semestre — 36 aulas · 30 horas</h3><div class="table-scroll"><table class="workload-table"><caption>Distribuição da carga horária do {semester}º semestre</caption><thead><tr><th>Conteúdo ou avaliação</th><th>Aulas teóricas</th><th>Aulas práticas</th><th>Total de aulas</th><th>Horas</th></tr></thead><tbody>{rows}</tbody><tfoot><tr><th scope="row">Total do semestre</th><td>{theory}</td><td>{practice}</td><td>{theory+practice}</td><td>30h</td></tr></tfoot></table></div>'
assessments=''
for semester in [1,2]:
 rows=''.join(f'''<tr><th scope="row">{a['code']}</th><td>{day(a['date'])}</td><td>{esc(a['scope'])}<small>Apresentações {', '.join(f'{n:02}' for n in a['presentations'])}</small></td><td>{a['points']}</td></tr>''' for a in d['assessments'] if a['semester']==semester)
 assessments+=f'<h3>{semester}º semestre — 3 provas e 2 trabalhos</h3><div class="table-scroll"><table><thead><tr><th>Avaliação</th><th>Data proposta</th><th>Conteúdos</th><th>Pontos</th></tr></thead><tbody>{rows}</tbody></table></div>'
body=f'''<nav class="breadcrumbs" aria-label="Navegação estrutural"><a href="../../../../classes.html">Aulas</a><span aria-hidden="true">/</span><span>INNI · 2027</span></nav><section class="course-hero"><p class="eyebrow">INNI · 3º ANO · CURSO ANUAL · 2027</p><h1 id="course-title">Redes de Computadores II<span class="accent">.</span></h1><p class="course-degree">{esc(m['degree'])}</p><p class="course-instructor">Professor: {esc(m['instructor'])}</p><p class="rc2-intro">Do endereçamento e roteamento IPv4 à programação cliente-servidor, administração de serviços e projeto lógico de rede.</p><div class="course-stats"><span><strong>{len(d['presentations'])}</strong> apresentações</span><span><strong>{m['hours']} h</strong> carga horária total</span><span><strong>{m['lessonCount']}</strong> aulas de {m['lessonMinutes']} min</span><span><strong>{m['theory']} h / {m['practice']} h</strong> teoria / prática</span></div><p class="rc2-note">{esc(m['workloadStatus'])}</p><div class="course-actions"><a class="text-link" href="plano-de-ensino.pdf">Plano de ensino (PDF)</a><a class="text-link secondary-action" href="{m['calendarFile']}">Calendário integrado 2027 (PDF)</a><a class="text-link secondary-action" href="{m['codeRepository']}" target="_blank" rel="noopener noreferrer">Códigos das aulas ↗</a></div></section><section class="rc2-section" id="carga-horaria"><h2>Distribuição da carga horária</h2><p>72 aulas de 50 minutos correspondem a 60 horas: 20 horas teóricas e 40 práticas. Cada semestre tem 30 aulas de conteúdos, práticas e trabalhos e 6 aulas para três provas. Os trabalhos integram as práticas.</p>{workload}</section><section class="rc2-section" id="apresentacoes"><h2>Apresentações por assunto</h2><p>Os links abrem o index.html de cada deck original. As atividades e os desafios constam das apresentações. A numeração original foi preservada; o deck 18 ainda não está disponível.</p>{blocks}</section><section class="rc2-section" id="avaliacoes"><h2>Provas e trabalhos</h2><p>{esc(m['evaluationNote'])}</p><p class="rc2-note">{esc(m['calendarNote'])}</p>{assessments}</section><section class="rc2-section"><h2>Complementação da ementa</h2><p>{esc(m['coverageNote'])}</p></section><a class="text-link back-link" href="../../../../classes.html">← Todas as disciplinas</a>'''
s=BeautifulSoup((COURSE/'index.html').read_text(),'html.parser');s.main.clear();s.main.append(BeautifulSoup(body,'html.parser'))
if not s.select_one('link[href="disciplina.css"]'):s.head.append(s.new_tag('link',rel='stylesheet',href='disciplina.css'))
(COURSE/'index.html').write_text(str(s).rstrip()+'\n');localize_file(COURSE/'index.html')
# The annual INNI offering belongs alongside, rather than inside, the semester offering.
p=ROOT/'classes.html';s=BeautifulSoup(p.read_text(),'html.parser')
card=s.select_one('a[href="teaching/2027/1/computer-networks-ii/"]')
status=card.select_one('.course-status');status.clear();span=s.new_tag('span',attrs={'data-i18n':'computerNetworksStatus'});span.string='72 aulas · 60 horas · INNI 2027';status.append(span)
if not s.select_one('#inni-anual'):
 semester=card.find_parent(class_='semester');card.extract()
 wrapper=s.new_tag('div',attrs={'class':'year-offerings'});semester.wrap(wrapper)
 annual=s.new_tag('section',attrs={'class':'semester','id':'inni-anual'})
 heading=BeautifulSoup('<div class="semester-heading"><h3><span data-i18n="annualCourse">Curso anual</span></h3><span class="term-code">2027</span></div>','html.parser')
 annual.append(heading);annual.append(card);wrapper.insert(0,annual)
p.write_text(str(s).rstrip()+'\n');localize_file(p);build_runtime()
print(f'INNI: {len(d["presentations"])} links diretos aos decks e 10 avaliações anuais publicáveis.')
