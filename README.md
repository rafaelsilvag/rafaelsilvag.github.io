# Rafael Silva Guimarães — site pessoal

Site estático em português, com opção de interface em inglês. Compatível com GitHub Pages e sem dependências para publicação.

## Páginas e idiomas

- `index.html`: perfil, pesquisa e links profissionais.
- `publications.html`: publicações selecionadas e acesso ao Google Scholar.
- `classes.html`: disciplinas organizadas por ano e semestre.
- `assets/style.css`: tema claro e estilos compartilhados.
- `assets/i18n.js`: alternância de idioma, gerada por `scripts/localize_site.py`.

Os botões **Português** e **English** alternam o perfil e a interface. A escolha é lembrada no navegador e transmitida nos links internos. O parâmetro `?lang=en` abre diretamente a interface em inglês; `?lang=pt-BR` abre em português. Sem JavaScript, o conteúdo padrão permanece em português. Títulos oficiais de publicações preservam o idioma original. Nomes das disciplinas e materiais didáticos permanecem em português, com aviso na interface em inglês.

Para ajustar traduções, edite o catálogo `PAIRS` em `scripts/localize_site.py` e execute `python3 scripts/localize_site.py`. Esse script exige BeautifulSoup e atua sobre os textos da interface, preservando a estrutura dos links e os materiais de ensino.

## Disciplinas

Cada disciplina tem seu próprio diretório, com um `index.html` independente. Apresentações HTML, PDFs e demais arquivos podem ser colocados diretamente nele e vinculados por caminhos relativos.

- `teaching/2027/1/computer-networks-ii/`: Redes de Computadores II — INNI, 3º ano, oferta anual de 2027.
- `teaching/2027/1/network-services/`: Serviços de Redes para Internet — Sistemas de Informação.

Serviços de Redes para Internet está organizada em 8 tópicos com até três subtópicos cada. O planejamento distribui 60 aulas em 72 horas (26 teóricas e 46 práticas), incluindo três provas e dois trabalhos. HTTP e DNS são estudados no host ou em VM antes de Docker e Docker Compose. CI/CD reúne testes, build, publicação e entrega. O projeto final ocupa quatro aulas (55–58). Cada tópico tem uma apresentação HTML e uma página de atividades. Consulte o README da disciplina para edição dos materiais.

O plano em PDF é exportado da própria planilha institucional, com as tabelas, os campos e os cabeçalhos do modelo. O script `scripts/prepare-teaching-plan.py` recebe o caminho do modelo XLSX e mantém a planilha editável em `.local/planos/network-services/` (fora do versionamento) e prepara uma cópia temporária para impressão. Somente o PDF é publicado no site. O arquivo original é preservado. A exportação PDF usa LibreOffice; a cópia de impressão inclui o plano preenchido e omite os anexos sem carga horária e a aba auxiliar.

## Prévia e publicação

Execute `python3 -m http.server 8000` na raiz e abra http://localhost:8000. No GitHub Pages, publique a branch `main` a partir da raiz do repositório.

A foto atual é o avatar público do GitHub, em 460 × 460 pixels. As publicações selecionadas foram obtidas do perfil público do Google Scholar e a lista completa continua vinculada ao perfil original.

Os vídeos de apoio estão em `videos/`, vinculados aos tópicos da disciplina com player nativo e carregamento sob demanda. Os códigos das aulas ficam em https://github.com/rafaelsilvag/servicos-de-redes-2027-1.

Redes de Computadores II usa os `index.html` originais em `slides_turmas/decks`, sem cópia ou alteração das apresentações. A fonte de organização é `teaching/2027/1/computer-networks-ii/programa.json`; reconstrua a página com `python3 scripts/build-computer-networks-course.py` e o PDF com `scripts/build-computer-networks-plan.py` (ReportLab). Há três provas e dois trabalhos em cada semestre. As datas usam os calendários integrado e de graduação em `teaching/2027/`, com confirmação da grade semanal pendente. A carga de INNI é 60h (72 aulas de 50 minutos): 20h teóricas e 40h práticas, distribuídas em 30h por semestre. O PDF segue o template institucional publicado em Serviços de Redes para Internet.
