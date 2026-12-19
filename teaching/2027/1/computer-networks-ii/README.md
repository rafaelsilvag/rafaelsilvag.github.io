# Redes de Computadores II — INNI — 2027

Oferta anual para o 3º ano de Informática para Internet Integrado ao Ensino Médio. A página usa diretamente os 19 `index.html` existentes em `slides_turmas/decks`, preservando a numeração 01–17, 19 e 20. Os desafios e atividades estão nos próprios slides. Não há deck 18 no material recebido.

`programa.json` reúne os links, conteúdos, cargas horárias e avaliações. Para atualizar a página, execute `python3 scripts/build-computer-networks-course.py`. O gerador não altera os decks. Para o PDF, execute `python3 scripts/build-computer-networks-plan.py` em um ambiente com ReportLab e pypdf. Valide com `python3 scripts/check-network-course.py`.

O plano reproduz o padrão do PDF de Serviços de Redes para Internet: margens, fonte Arial, cabeçalho institucional, rótulos verdes, tabelas e seções. A identificação permanece como curso técnico integrado INNI. A carga total é 60h, equivalente a 72 aulas de 50 minutos: 24 aulas teóricas (20h) e 48 práticas (40h). Cada semestre tem 36 aulas (30h): 30 de conteúdos/práticas/trabalhos e 6 para três provas. A distribuição por unidade está em `theoryLessons` e `practiceLessons`; o PDF converte as quantidades para horas e minutos, evitando arredondamentos. Os trabalhos integram as práticas. A página da disciplina também apresenta as tabelas de carga por unidade e semestre, sincronizadas com esse planejamento.

O gerador reutiliza o logo incorporado no PDF de Serviços de Redes para Internet. Os modelos XLSX originais permanecem preservados e não são publicados. A cópia original de referência fica em `.local/planos/computer-networks-ii/`. Somente o PDF é publicado. A recuperação paralela permanece em seção adicional.

Cada semestre prevê três provas e dois trabalhos, com proposta de 10 pontos por instrumento e 100 pontos anuais. Datas e conteúdos estão no site e no PDF, baseados no calendário integrado de 2027. As datas são propostas para ajustar à grade da turma.

A ementa do modelo foi preservada. FTP, e-mail, Windows, compartilhamento e administração de usuários/grupos/domínios requerem complementação, pois não têm apresentação específica entre os decks recebidos.
