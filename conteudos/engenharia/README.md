# VF05–VF07 — Biblioteca acadêmica integrada

Projeto didático que evolui a [biblioteca POO VF04](../poo/README.md) para requisitos verificáveis, arquitetura em camadas, persistência real, API HTTP e interface web. O domínio Python original continua sendo a fonte das regras (livro 14 dias; ebook 7 dias). O projeto Java VF04 permanece executável e é usado como referência de comparação.

## Rodar no VS Code

Pré-requisito: Python 3.12. O aplicativo usa apenas a biblioteca padrão, sem instalar banco externo ou framework. A partir da raiz do repositório:

```bash
git clone https://github.com/Videirafoo/Videirafoo.git
cd Videirafoo
code .
python -m conteudos.engenharia.api
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000) no navegador. A base padrão é criada em `conteudos/engenharia/biblioteca-vf07.sqlite3`, ignorada pelo Git. Para outra base/porta:

```bash
python -m conteudos.engenharia.api --db conteudos/engenharia/demo.sqlite3 --port 8080
```

Pare com Ctrl+C. Não exponha a aplicação à internet ou use dados pessoais reais: não há autenticação, autorização de usuários, TLS ou histórico de devoluções. A rota de saúde verifica o processo, não a integridade do banco.

## Estrutura

| Arquivo | Responsabilidade |
|---|---|
| [biblioteca.py](../poo/python/biblioteca.py) | Entidades, invariantes, prazos |
| [contratos.py](./contratos.py) | Porta de persistência e tipos oferecidos |
| [servico.py](./servico.py) | Casos de uso |
| [repositorios.py](./repositorios.py) | Adaptadores em memória e SQLite |
| [api.py](./api.py) | Adaptador HTTP, JSON e tratamento de erros |
| [index.html](./index.html) / [app.js](./app.js) | Interface responsiva |
| [test_engenharia.py](./test_engenharia.py) | Testes de contrato, integração e aceitação HTTP |
| [smoke_browser.py](./smoke_browser.py) | Smoke de navegador (opcional) |
| [ENGENHARIA.md](./ENGENHARIA.md) | Requisitos, UML, SOLID, ADRs e rastreabilidade |

## API HTTP

| Verbo e rota | Entrada e resultado |
|---|---|
| GET /healthz | 200: processo local respondendo |
| GET /api/estado | 200: catálogo e empréstimos ativos |
| POST /api/itens | código, título, tipo (`livro` ou `ebook`); 201 |
| POST /api/emprestimos | código, leitor, início YYYY-MM-DD; 201 com vencimento |
| POST /api/devolucoes | código; 200 |

Os campos JSON são `codigo`, `titulo`, `tipo`, `leitor`, `inicio`. Respostas de erro relevantes: 400 JSON inválido, 403 Host não autorizado, 404 recurso/rota ausente, 409 conflito, 413 tamanho inválido, 415 mídia inválida, 422 dados inválidos, 503 falha de armazenamento/processo. Não é uma API pública.

Exemplo (Bash, servidor em execução):

```bash
curl -X POST http://127.0.0.1:8000/api/itens -H 'Content-Type: application/json' -d '{"codigo":"L1","titulo":"Lógica","tipo":"livro"}'
curl -X POST http://127.0.0.1:8000/api/emprestimos -H 'Content-Type: application/json' -d '{"codigo":"L1","leitor":"Aluno fictício","inicio":"2027-03-01"}'
curl http://127.0.0.1:8000/api/estado
curl -X POST http://127.0.0.1:8000/api/devolucoes -H 'Content-Type: application/json' -d '{"codigo":"L1"}'
```

Use um código diferente se repetir o exemplo em uma base já existente. O prazo esperado do primeiro empréstimo é 15/03/2027.

## Testes reproduzíveis

```bash
python -m unittest discover -s conteudos/poo/python -v
python -m unittest discover -s conteudos/engenharia -v
node --check conteudos/engenharia/app.js
```

Para executar o smoke visual opcional, instale Playwright apenas no ambiente de testes:

```bash
python -m pip install playwright==1.62.0
python -m playwright install chromium
python -m conteudos.engenharia.smoke_browser
```

A CI também instala o Chromium e suas dependências. Consulte os resultados no PR: 17 testes novos foram aprovados localmente; a regressão VF04 (9 testes Python) também passou. A execução visual local não foi concluída por ausência do binário Chromium.

## Demonstração VF07 — critério de aceitação

1. Inicie o serviço e cadastre L1 (livro), E1 (ebook).
2. Empreste ambos para um leitor fictício em 01/03/2027.
3. Confira os prazos 15/03 e 08/03, respectivamente.
4. Reinicie o processo e confirme a persistência dos dois empréstimos.
5. Devolva L1; apenas L1 deve aparecer disponível.
6. Tente emprestar E1 novamente pela API: 409, sem mudar o estado.
7. Execute os testes e registre o SHA e a CI.

## Limites e próxima evolução

Esta é uma versão local integrada de estudo, não um serviço comercial. SQLite grava um snapshot pequeno em transação; em escala, evolua para operações incrementais, histórico, migrações versionadas e gestão de concorrência. Não há publicação externa ou tag de release nesta entrega. Para publicar, revise segurança, usuários, acessibilidade, backup e infraestrutura, e siga o [roadmap](../../ROADMAP.md).
