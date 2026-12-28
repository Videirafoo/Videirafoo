# Roadmap educacional 2027

Escopo: repositórios públicos educacionais de `Videirafoo`. Este plano não é calendário acadêmico oficial. O histórico do trabalho continua em [ROADMAP_CONTEUDO.md](./ROADMAP_CONTEUDO.md).

| Período | Entregável | Evidência de conclusão |
|---|---|---|
| Janeiro — Fundamentos | Catálogo, READMEs, trilha Python e exercícios revisados | Links válidos, execução reproduzível e checklist |
| Fevereiro — Algoritmos | Busca, ordenação, matrizes, recursividade e Big O | Visualização, exercícios e testes com casos-limite |
| Março — POO | Classes, objetos, encapsulamento em Python e Java | Dois projetos pequenos com testes e documentação |
| Abril — Engenharia de Software | Requisitos, UML, arquitetura, Git e testes | Diagramas, decisões e PR revisado |
| Maio — Aplicações | APIs, SQL, interfaces e integração | Aplicação com persistência, validação e testes HTTP |
| Junho — Projeto integrado | Aplicação acadêmica completa | Documentação, CI verde, demonstração e publicação |

## Blocos de trabalho

- [ ] VF01 — Consolidar catálogo, instalação e currículo; revisar documentação após o merge.
- [ ] VF02 — Homologar inventário, links, imagens, âncoras e evidências automatizadas. Não confundir ausência de teste com aprovação.
- [ ] VF03 — Laboratório de algoritmos: passos, diferenças de custo, desafios e feedback. Homologar integração e acessibilidade.
- [x] VF04 — Projetos POO em Python e Java, seis exercícios progressivos e CI de paridade ([código e documentação](./conteudos/poo/README.md)). Validação: 9 casos locais em Python e 9 em Java; consulte as execuções da CI para homologação do commit.
- [x] VF05 — Engenharia aplicada: requisitos, UML, SOLID, ADRs, porta de persistência e testes de contrato ([documentação](./conteudos/engenharia/ENGENHARIA.md)).
- [x] VF06 — API HTTP local e SQLite com transações, validações, persistência e testes de integração ([execução](./conteudos/engenharia/README.md)).
- [ ] VF07 — MVP acadêmico integrado implementado: interface web local, demonstração, 17 novos testes locais e smoke de navegador em CI. Publicação externa, revisão de segurança/acessibilidade e tag de release continuam pendentes.

## Critérios transversais

Cada conteúdo tem objetivo, exemplos executáveis, exercícios, feedback, explicação, testes quando aplicável e registro do que ainda não foi verificado. A cobertura histórica está em [QUALITY.md](./QUALITY.md); resultados atuais devem vir da CI. Não publicar dados privados ou apresentar contribuições externas como aceitas sem merge.

## Crescimento orgânico

Publicar um tutorial pesquisável e um desafio por semana em português, ligados ao código original. Priorizar questões reais de estudantes, exemplos reproduzíveis e revisão de PRs; não perseguir badges nem métricas artificiais.
