# Serviços de Redes para Internet — 2027/1

A disciplina acompanha a evolução da infraestrutura de uma aplicação web simples, que será fornecida pelo professor. A linguagem e o repositório da aplicação-base serão definidos para a turma. O foco é a comunicação entre serviços, sua composição com Docker/Compose, a entrega por CI/CD e a operação do ambiente.

## Organização

HTTP e DNS são apresentados primeiro no host ou em uma VM do laboratório. Os mesmos serviços são depois executados em containers e integrados com Compose. O T1 é entregue após Docker Compose, na aula 32.

Oito tópicos, com até três subtópicos cada, distribuem 54 aulas de conteúdo e projeto. As três provas ocupam outras seis aulas. Total: 60 aulas planejadas, correspondentes a 72 horas (26 teóricas e 46 práticas). Datas e agrupamento em encontros dependem do calendário acadêmico.

| Tópico ou avaliação | Aulas | Quantidade de aulas | Teoria (h) | Prática (h) | Total (h) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1. Fundamentos de redes para aplicações | 1–8 | 8 | 6 | 4 | 10 |
| 2. Serviços HTTP e DNS | 9–16 | 8 | 4 | 6 | 10 |
| Prova 1 | 17–18 | 2 | 2 | 0 | 2 |
| 3. Docker e execução de serviços | 19–26 | 8 | 4 | 6 | 10 |
| 4. Docker Compose e integração de serviços | 27–32 | 6 | 2 | 5 | 7 |
| 5. Banco de dados e ambiente integrado | 33–38 | 6 | 2 | 5 | 7 |
| Prova 2 | 39–40 | 2 | 2 | 0 | 2 |
| 6. CI/CD de aplicações com containers | 41–50 | 10 | 2 | 11 | 13 |
| 7. Monitoramento e diagnóstico | 51–54 | 4 | 0 | 5 | 5 |
| 8. Projeto final e apresentação | 55–58 | 4 | 0 | 4 | 4 |
| Prova 3 | 59–60 | 2 | 2 | 0 | 2 |
| **Total** | | **60** | **26** | **46** | **72** |

## Materiais por tópico

Todos os arquivos ficam diretamente neste diretório:

- `topico-01.html` a `topico-08.html`: páginas reservadas para futuras apresentações HTML.
- `atividade-topico-01.html` a `atividade-topico-08.html`: roteiros de atividades e entregas por tópico.
- `aula-01.html` a `aula-60.html` e `atividade-01.html` a `atividade-60.html`: detalhamento individual sincronizado com a distribuição atual.
- `plano-de-ensino.pdf`: exportação da planilha institucional.
- `programa.json`: fonte da organização de tópicos, aulas, atividades e avaliações.
- `disciplina.css`: estilos específicos da disciplina.

Ao produzir slides, edite o `topico-NN.html` correspondente, retire o aviso de preparação e atualize o rótulo do link no índice. Use links relativos para os arquivos da disciplina. Os URLs antigos dos tópicos 9 e 10 levam ao material atualizado de monitoramento e projeto final.

Execute `python3 scripts/build-network-course.py` na raiz para reconstruir o índice e criar materiais ausentes. Páginas existentes são preservadas. Para aplicar uma revisão curricular aos roteiros e apresentações ainda planejados, use `--refresh-materials`; essa opção reescreve os HTMLs de materiais e deve ser usada somente quando essa substituição for intencional.

Somente o PDF é publicado no site. A versão editável fica em `.local/planos/network-services/plano-de-ensino.xlsx`, fora do versionamento; ela deve ser mantida no ambiente de autoria. O plano é preparado por `scripts/prepare-teaching-plan.py`, recebendo o caminho do modelo XLSX e usando essa cópia editável local, e exportado para PDF no LibreOffice. O modelo original é preservado. A interface tem opção de inglês; os materiais pedagógicos permanecem em português.

## Avaliações propostas

| Avaliação | Marco | Aulas | Data proposta | Pontos |
| --- | --- | --- | --- | ---: |
| P1 | Fundamentos de redes, IPv4 e serviços HTTP/DNS | 17 a 18 | 16/03/2027 | 20 |
| T1 | HTTP/DNS e aplicação com Docker Compose | 32 | 13/04/2027 | 20 |
| P2 | Docker, Compose, banco de dados e integração de serviços | 39 a 40 | 18/05/2027 | 20 |
| T2 | Projeto final com CI/CD, monitoramento e recuperação | 55 a 58 | 15/06/2027 | 20 |
| P3 | CI/CD, testes, homologação, rollback, monitoramento e diagnóstico | 59 a 60 | 22/06/2027 | 20 |

Os dois trabalhos evoluem o mesmo ambiente. Cada prova é uma avaliação dividida em duas aulas. As datas propostas seguem o calendário de graduação de 2027 e dependem da confirmação da grade semanal. Aprovação, recuperação e segunda chamada seguem as normas institucionais.

## Vídeos e código em sala

Os vídeos originais ficam em `videos/`, na raiz do site. O campo `videos` de cada tópico em `programa.json` associa os arquivos a seus títulos e descrições. Os players ficam na página de apresentação do tópico, com links no índice e nas atividades. O carregamento começa quando solicitado pelo aluno.

- Tópico 1: `enderecoip.mp4` e `firewall.mp4` (apoio à revisão de IP, portas e regras de acesso).
- Tópico 2: `proxyreverso.mp4`.
- Tópico 3: `dockerkubernets.mp4` (Kubernetes é complementar, sem nova unidade obrigatória).

O link **Códigos das aulas** aponta para https://github.com/rafaelsilvag/servicos-de-redes-2027-1, também configurado em `metadata.codeRepository`.

Para conferir o currículo, os links e os materiais, execute `python3 scripts/check-network-course.py` na raiz.
