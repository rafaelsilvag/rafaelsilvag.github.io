"""Build the INNI teaching-plan PDF from the course catalog and supplied technical model."""
from pathlib import Path
from html import escape
from datetime import date
import json
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parents[1];COURSE=ROOT/'teaching/2027/1/computer-networks-ii'
d=json.loads((COURSE/'programa.json').read_text());m=d['metadata']
for name,filename in [('Body','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+filename))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='PlanBody',fontName='Body',fontSize=9,leading=12,spaceAfter=7))
styles.add(ParagraphStyle(name='PlanSmall',parent=styles['PlanBody'],fontSize=8,leading=10.5,spaceAfter=1))
styles.add(ParagraphStyle(name='PlanTitle',fontName='Bold',fontSize=16,leading=20,spaceAfter=10))
styles.add(ParagraphStyle(name='PlanSection',fontName='Bold',fontSize=9,leading=12))
W,H=landscape(A4);WIDTH=W-68;GREEN=colors.HexColor('#b6d7a8');LINE=colors.HexColor('#647067')
def p(text,small=False):return Paragraph(escape(str(text)).replace('\n','<br/>'),styles['PlanSmall' if small else 'PlanBody'])
def section(text):
 t=Table([[Paragraph(escape(text),styles['PlanSection'])]],colWidths=[WIDTH]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),GREEN),('BOX',(0,0),(-1,-1),.5,LINE),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));return t
def table(rows,widths,header=True):
 t=Table([[p(c,True) for c in row] for row in rows],colWidths=widths,repeatRows=1 if header else 0)
 commands=[('GRID',(0,0),(-1,-1),.4,LINE),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7)]
 if header:commands.append(('BACKGROUND',(0,0),(-1,0),GREEN))
 t.setStyle(TableStyle(commands));return t
def day(value):
 dt=date.fromisoformat(value)
 return dt.strftime('%d/%m/%Y')+'\n'+['segunda-feira','terça-feira','quarta-feira','quinta-feira','sexta-feira','sábado','domingo'][dt.weekday()]
story=[]
def header(text,first=False):
 if first:
  logo=ROOT/Path(d['presentations'][0]['source']).parent/'assets/ifes-cachoeiro.png'
  h=Table([[Image(str(logo),width=155,height=75.7),Paragraph('Plano de Ensino<br/>Cursos Técnicos · INNI',styles['PlanTitle'])]],colWidths=[205,WIDTH-205]);h.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE')]));story.append(h)
 else:story.append(Paragraph('Redes de Computadores II · INNI · 2027',styles['PlanTitle']))
 story.extend([p(text,True),Spacer(1,5)])
def prose(title,text):story.extend([section(title),Spacer(1,6),p(text)])
header('Informática para Internet Integrado ao Ensino Médio · 3º ano · Ano letivo de 2027',True)
fields=[['CAMPUS',m['campus']],['CURSO / SIGLA',m['degree']+' — INNI'],['COMPONENTE CURRICULAR',m['title']],['CARGA HORÁRIA PROPOSTA',f"Total: {m['hours']} h | Teórica: {m['theory']} h | Prática: {m['practice']} h"],['MODALIDADE','Presencial; carga a distância não indicada para esta proposta'],['PRÁTICA PROFISSIONAL INTEGRADA','Sim, conforme modelo; carga específica: [PREENCHER]'],['PROFESSOR',m['instructor']],['TURMA / PERÍODO LETIVO',m['className']+' / 2027'],['PERÍODO DE EXECUÇÃO','1º semestre: 02/02 a 01/07/2027 | 2º semestre: 26/07 a 20/12/2027'],['ATENDIMENTO PREVISTO',m['attendance']],['SITUAÇÃO DO PLANO','Proposta de atualização; não analisado']]
story.extend([table(fields,[205,WIDTH-205],False),Spacer(1,8),p(m['workloadStatus'],True),Spacer(1,5)])
prose('EMENTA (conforme o modelo fornecido)',m['syllabus'])
prose('OBJETIVO GERAL',m['generalObjective'])
story.append(PageBreak());header('Objetivos e distribuição proposta dos conteúdos')
prose('OBJETIVOS ESPECÍFICOS','\n'.join(f'{i}. {text}' for i,text in enumerate(m['specificObjectives'],1)))
story.extend([section('CONTEÚDO PROGRAMÁTICO E CARGA HORÁRIA'),Spacer(1,7)])
rows=[['CONTEÚDO','SLIDES','SEM.','TEÓRICA (h)','PRÁTICA (h)']]
for u in d['units']:rows.append([u['title'],', '.join(f'{n:02}' for n in u['presentations']),u['semester'],u['theory'],u['practice']])
rows.append(['TOTAL ANUAL','19 apresentações','1 e 2',36,72])
story.extend([table(rows,[WIDTH-260,85,35,70,70]),Spacer(1,7),p('Distribuição proposta: 54 horas em cada semestre. As cargas dos blocos incluem as práticas, avaliações e devolutivas pertinentes. A grade semanal precisa ser compatibilizada com a carga total do componente.',True)])
story.append(PageBreak());header('Metodologia e avaliações · Datas propostas conforme calendário integrado; ajustar à grade da turma.')
prose('METODOLOGIAS E RECURSOS UTILIZADOS',m['methodology'])
prose('SISTEMA DE AVALIAÇÃO',m['evaluationNote'])
for semester in [1,2]:
 story.append(p(f'{semester}º semestre — 3 provas e 2 trabalhos, total de 50 pontos'))
 rows=[['INSTRUMENTO','DATA PROPOSTA','CONTEÚDOS / ESCOPO','PONTOS']]
 for a in d['assessments']:
  if a['semester']==semester:rows.append([a['code']+' — '+a['kind'],day(a['date']),a['scope'],a['points']])
 story.extend([table(rows,[140,110,WIDTH-300,50]),Spacer(1,2)])

story.append(PageBreak());header('Recuperação paralela e acompanhamento pedagógico')
prose('ESTRATÉGIAS DE RECUPERAÇÃO PARALELA','Retomada dos conteúdos após as devolutivas, atendimento individual, revisão de configurações e novas atividades de verificação. Os instrumentos abaixo são uma proposta de acompanhamento e não acrescentam avaliações à pontuação regular. A forma de registro e os critérios de recuperação seguem as normas e orientações institucionais aplicáveis.')
rows=[['SEMESTRE / INSTRUMENTO','CONTEÚDO DE REFERÊNCIA','PERÍODO DE OFERTA','VALOR DE REFERÊNCIA']]
for a in d['assessments']:rows.append([f"{a['semester']}º / {a['code']}",a['scope'],'Após a devolutiva, em data a definir',a['points']])
story.extend([table(rows,[105,WIDTH-330,165,60]),Spacer(1,12)])
prose('AÇÕES PEDAGÓGICAS ADEQUADAS ÀS NECESSIDADES ESPECÍFICAS DOS DISCENTES','Adaptações de recursos, atividades e instrumentos serão planejadas conforme as necessidades identificadas dos estudantes, em articulação com as equipes pedagógica e do Napne. Cada situação será analisada individualmente, preservando os objetivos de aprendizagem.')
story.append(PageBreak());header('Integração curricular, referências e materiais de estudo')
prose('DIÁLOGOS COM A INOVAÇÃO, INTERDISCIPLINARIDADE, EXTENSÃO E PESQUISA','Integração entre redes, programação e administração de sistemas. O projeto lógico articula endereçamento, roteamento, serviços e uma aplicação em containers, com documentação, testes e apresentação ao vivo. As atividades de sockets aproximam protocolos de transporte do desenvolvimento de aplicações. Não há ação de extensão adicional definida no material recebido.')
prose('REFERÊNCIAS DO MODELO',m['bibliography'].strip())
prose('MATERIAIS DIDÁTICOS','Apresentações autorais 01–17, 19 e 20, com seus desafios e atividades. Os links do site abrem diretamente o index.html de cada diretório em slides_turmas/decks. A numeração dos arquivos originais foi preservada.')
prose('COMPLEMENTAÇÃO DA EMENTA',m['coverageNote'])
for title,url in [('Página da disciplina','https://rafaelsilvag.github.io/teaching/2027/1/computer-networks-ii/'),('Calendário integrado de 2027','https://rafaelsilvag.github.io/teaching/2027/calendario_integrado_2027.pdf'),('Repositório indicado nas apresentações',m['codeRepository'])]:
 story.append(Paragraph(escape(title)+': <link href="'+url+'" color="#1d4ed8">'+url+'</link>',styles['PlanSmall']))
story.append(Spacer(1,10));story.append(p('Os arquivos originais das apresentações e o modelo XLSX foram preservados. As datas e a distribuição de horas são propostas para conferência docente.',True))
def footer(canvas,doc):
 canvas.saveState();canvas.setStrokeColor(LINE);canvas.line(34,29,W-34,29);canvas.setFont('Body',7);canvas.drawString(34,18,'Ifes · Campus Cachoeiro de Itapemirim · INNI · 2027');canvas.drawRightString(W-34,18,f'Página {doc.page}');canvas.restoreState()
assert sum(u['theory'] for u in d['units'])==m['theory'] and sum(u['practice'] for u in d['units'])==m['practice']
for semester in [1,2]:
 subset=[a for a in d['assessments'] if a['semester']==semester]
 assert len(subset)==5 and sum(a['code'].startswith('P') for a in subset)==3 and sum(a['points'] for a in subset)==50
SimpleDocTemplate(str(COURSE/'plano-de-ensino.pdf'),pagesize=landscape(A4),leftMargin=34,rightMargin=34,topMargin=24,bottomMargin=40,title='Plano de Ensino — Redes de Computadores II — INNI — 2027',author=m['instructor']).build(story,onFirstPage=footer,onLaterPages=footer)
print('Plano de ensino INNI em PDF atualizado.')
