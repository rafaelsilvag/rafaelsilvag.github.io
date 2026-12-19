"""Build the INNI PDF using the Network Services plan's institutional layout."""
from pathlib import Path
from io import BytesIO
from html import escape
from datetime import date
import json
from pypdf import PdfReader
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / 'teaching/2027/1/computer-networks-ii'
d = json.loads((COURSE / 'programa.json').read_text())
m = d['metadata']
MODEL = ROOT / 'teaching/2027/1/network-services/plano-de-ensino.pdf'
# Reuse the published model's embedded horizontal Ifes logo.
logo = next(image for image in PdfReader(MODEL).pages[0].images if image.name.endswith('.jp2'))
for name, filename, fallback in [('Body', 'Arial.ttf', 'LiberationSans-Regular.ttf'), ('Bold', 'Arial_Bold.ttf', 'LiberationSans-Bold.ttf')]:
    font = Path('/usr/share/fonts/truetype/msttcorefonts') / filename
    if not font.exists():
        font = Path('/usr/share/fonts/truetype/liberation2') / fallback
    pdfmetrics.registerFont(TTFont(name, str(font)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold', italic='Body', boldItalic='Bold')
WIDTH = 684
GREEN = colors.HexColor('#b6d7a8')
styles = {name: ParagraphStyle(name, fontName='Bold' if name == 'heading' else 'Body', fontSize=size, leading=leading, alignment=1 if name == 'heading' else 0)
          for name, size, leading in [('body', 10.5, 12.2), ('small', 9.2, 10.8), ('heading', 10.5, 12.2)]}

def p(text, style='body'):
    return Paragraph(escape(str(text)).replace('\n', '<br/>'), styles[style])

def table(rows, widths, header=False, spans=(), small=False, heights=None):
    t = Table([[p(c, 'small' if small else 'body') if isinstance(c, (str, int)) else c for c in row] for row in rows], colWidths=widths, rowHeights=heights, repeatRows=1 if header else 0)
    commands = [('GRID', (0, 0), (-1, -1), .5, colors.black), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 2), ('RIGHTPADDING', (0, 0), (-1, -1), 2),
                ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]
    if header:
        commands.append(('BACKGROUND', (0, 0), (-1, 0), GREEN))
    commands += [('SPAN', start, end) for start, end in spans]
    t.setStyle(TableStyle(commands))
    return t

def section(title, text=None, small=False):
    story.append(table([[p(title, 'heading')]], [WIDTH], header=True))
    if text is not None:
        story.append(table([[text]], [WIDTH], small=small))

def hours(lessons):
    minutes = lessons * m['lessonMinutes']
    h, minutes = divmod(minutes, 60)
    return f'{h}h{minutes:02}' if minutes else f'{h}h'

def day(value):
    dt = date.fromisoformat(value)
    return dt.strftime('%d/%m/%Y') + ' (' + ['seg.', 'ter.', 'qua.', 'qui.', 'sex.', 'sáb.', 'dom.'][dt.weekday()] + ')\nproposta'

assert m['hours'] * 60 == m['lessonCount'] * m['lessonMinutes'] == 3600
assert sum(u['theoryLessons'] for u in d['units']) * m['lessonMinutes'] == m['theory'] * 60
assert sum(u['practiceLessons'] for u in d['units']) * m['lessonMinutes'] == m['practice'] * 60
for semester in [1, 2]:
    assert sum(u['theoryLessons'] + u['practiceLessons'] for u in d['units'] if u['semester'] == semester) == 36

story = []
header = table([[Image(BytesIO(logo.data), width=165, height=165 * 297 / 608), p('Plano de Ensino\nCursos Técnicos Integrados', 'heading')]], [201, WIDTH - 201], heights=[85])
story.append(header)
rows = [
    ['CAMPUS', m['campus'], '', '', '', '', ''],
    ['CURSO', m['degree'] + ' (INNI)', '', '', '', '', ''],
    ['COMPONENTE CURRICULAR', m['title'], '', '', '', '', ''],
    ['CARGA HORÁRIA', 'Total', '60h', 'Teórica', '20h', 'Prática', '40h'],
    ['NATUREZA DA DISCIPLINA', 'Ensino', '60h', 'Extensão', 'Não prevista', '', ''],
    ['MODALIDADE DA DISCIPLINA', 'Presencial', '60h', 'A distância', 'Não prevista', '', ''],
    ['PROFESSOR', m['instructor'], '', '', '', '', ''],
    ['TURMA', m['className'] + ' - INNI', '', '', '', '', ''],
    ['PERÍODO LETIVO', '2027 - anual', '', '', '', '', ''],
    ['PERÍODO DE EXECUÇÃO', '02/02 a 01/07/2027; 26/07 a 20/12/2027', '', '', '', '', ''],
    ['DIA E HORÁRIO DE ATENDIMENTO', m['attendance'], '', '', '', '', '']]
spans = [((1, i), (6, i)) for i in [0, 1, 2, 6, 7, 8, 9, 10]] + [((4, i), (6, i)) for i in [4, 5]]
label_style = ParagraphStyle('label', parent=styles['heading'], alignment=0)
for row in rows:
    row[0] = Paragraph(escape(row[0]), label_style)
fields = table(rows, [201, 97, 116, 80, 75, 44, 71], spans=spans)
fields.setStyle(TableStyle([('BACKGROUND', (0, 0), (0, -1), GREEN)]))
story.append(fields)
section('EMENTA', m['syllabus'])
section('OBJETIVOS GERAIS', m['generalObjective'])
section('OBJETIVOS ESPECÍFICOS', '\n'.join(m['specificObjectives']))

story.append(PageBreak())
rows = [[p('CONTEÚDO PROGRAMÁTICO', 'heading'), p('CARGA HORÁRIA\nTEÓRICA', 'heading'), p('CARGA HORÁRIA\nPRÁTICA', 'heading')]]
for semester in [1, 2]:
    rows.append([f'{semester}º SEMESTRE - 36 aulas / 30 horas', '', ''])
    for u in [u for u in d['units'] if u['semester'] == semester]:
        slides = ', '.join(f'{n:02}' for n in u['presentations'])
        count = u['theoryLessons'] + u['practiceLessons']
        rows.append([f"{u['title']} ({count} aulas; slides {slides})", hours(u['theoryLessons']), hours(u['practiceLessons'])])
rows.append(['TOTAL ANUAL - 72 aulas de 50 minutos = 60 horas', '20h', '40h'])
story.append(table(rows, [548, 68, 68], header=True, small=True))
section('ORGANIZAÇÃO DAS AULAS', 'Cada semestre: 30 aulas de conteúdo, práticas e trabalhos + 6 aulas para três provas (2 aulas por prova). Os dois trabalhos de cada semestre integram as práticas. As cargas por bloco incluem as atividades previstas; horas apresentadas em h/min.', small=True)
section('PRÉ-REQUISITOS E/OU CORREQUISITOS', 'Conforme o PPC do curso; informação não indicada no modelo recebido.', small=True)

story.append(PageBreak())
section('METODOLOGIAS UTILIZADAS E RECURSOS', m['methodology'], small=True)
section('SISTEMA DE AVALIAÇÃO', m['evaluationNote'], small=True)
for semester in [1, 2]:
    section(f'{semester}º SEMESTRE - 3 PROVAS E 2 TRABALHOS')
    rows = [['INSTRUMENTO', 'CONTEÚDOS', 'PONTUAÇÃO', 'DATA']]
    for a in d['assessments']:
        if a['semester'] == semester:
            rows.append([a['code'] + ' - ' + a['kind'], a['scope'], a['points'], day(a['date'])])
    rows.append(['TOTAL DO SEMESTRE', '3 provas e 2 trabalhos', 50, ''])
    story.append(table(rows, [190, 290, 84, 120], header=True, small=True))
section('OBSERVAÇÕES SOBRE O CALENDÁRIO', m['calendarNote'], small=True)

story.append(PageBreak())
section('AÇÕES PEDAGÓGICAS ADEQUADAS ÀS NECESSIDADES ESPECÍFICAS DOS DISCENTES\n(Apenas quando identificadas as necessidades)', 'Adaptações de recursos, atividades e instrumentos serão planejadas conforme as necessidades identificadas dos estudantes, em articulação com as equipes pedagógica e do Napne. Cada situação será analisada individualmente, preservando os objetivos de aprendizagem.')
section('DIÁLOGOS COM A INOVAÇÃO, INTERDISCIPLINARIDADE E PESQUISA', 'Integração entre redes, programação e administração de sistemas. O projeto lógico articula endereçamento, roteamento, serviços e uma aplicação em containers, com documentação, testes e apresentação ao vivo. As atividades de sockets aproximam protocolos de transporte do desenvolvimento de aplicações. Não há ação de extensão adicional definida no material recebido.')
section('REFERÊNCIA - FORMATO ABNT')
section('Bibliografia Básica (títulos, periódicos, etc.)')
story.append(table([['Título/Periódico', 'Autor', 'Ed.', 'Local', 'Editora', 'Ano'], ['Dominando Linux - A Bíblia', 'DANESH, A.', 'Não informada', 'São Paulo', 'Makron', '2000'], ['Linux - Redes e Servidores', 'MORIMOTO, Carlos E.', '2ª', 'Não informado', 'Não informada', '2006']], [235, 155, 60, 85, 89, 60], small=True))
section('Bibliografia Complementar (títulos, periódicos, etc.)', 'Não indicada no modelo recebido. Referências básicas preservadas; dados bibliográficos ausentes precisam de conferência docente.', small=True)
section('MATERIAIS DIDÁTICOS E COMPLEMENTAÇÃO DA EMENTA', 'Apresentações autorais 01-17, 19 e 20, com atividades e desafios. Os links da página da disciplina abrem o index.html original de cada deck. ' + m['coverageNote'], small=True)
for title, url in [('Página da disciplina', 'https://rafaelsilvag.github.io/teaching/2027/1/computer-networks-ii/'), ('Calendário integrado 2027', 'https://rafaelsilvag.github.io/teaching/2027/calendario_integrado_2027.pdf'), ('Códigos das aulas', m['codeRepository'])]:
    paragraph = Paragraph(escape(title) + ': <link href="' + url + '" color="#1d4ed8">' + url + '</link>', styles['small'])
    story.append(table([[paragraph]], [WIDTH]))
section('SITUAÇÃO DO PLANO', 'Proposta de atualização - não analisado.', small=True)

story.append(PageBreak())
section('ESTRATÉGIAS DE RECUPERAÇÃO PARALELA', 'Retomada dos conteúdos após as devolutivas, atendimento individual, revisão de configurações e novas atividades de verificação. Os instrumentos abaixo são uma proposta de acompanhamento e não acrescentam avaliações à pontuação regular. A forma de registro e os critérios de recuperação seguem as normas e orientações institucionais aplicáveis.')
rows = [['SEMESTRE / INSTRUMENTO', 'CONTEÚDO DE REFERÊNCIA', 'PERÍODO DE OFERTA', 'VALOR DE REFERÊNCIA']]
for a in d['assessments']:
    rows.append([f"{a['semester']}º / {a['code']}", a['scope'], 'Após a devolutiva, em data a definir', a['points']])
story.append(table(rows, [120, 310, 160, 94], header=True, small=True))
section('PRÁTICA PROFISSIONAL INTEGRADA', 'Prevista no modelo técnico original. A carga específica da PPI precisa ser definida no âmbito das 60 horas do componente, conforme o planejamento institucional.', small=True)
SimpleDocTemplate(str(COURSE / 'plano-de-ensino.pdf'), pagesize=landscape(A4), leftMargin=54, rightMargin=841.89-54-WIDTH, topMargin=54, bottomMargin=54, title='Plano de Ensino - Redes de Computadores II - INNI - 2027', author=m['instructor']).build(story)
print('PDF INNI atualizado no padrão institucional de Serviços de Redes para Internet: 60h / 72 aulas.')
