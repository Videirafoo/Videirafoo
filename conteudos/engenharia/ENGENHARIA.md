# VF05 — Engenharia de Software aplicada

## 1. Requisitos e critérios de aceitação

A biblioteca de estudo possui um operador local. O usuário do navegador é tratado como operador único; o leitor é um nome fictício associado ao empréstimo, não uma conta.

| ID | Requisito verificável | Critério | Evidência |
|---|---|---|---|
| RF01 | Cadastrar item | Código/título válidos e sem chave repetida | teste de fluxo e conflito |
| RF02 | Emprestar item | Uma operação ativa por código; prazo do tipo | teste de fluxo completo e concorrência |
| RF03 | Devolver item | Libera disponibilidade, não apaga catálogo | teste de fluxo e HTTP |
| RF04 | Listar estado | Catálogo e ativos consistentes | teste de leitura e HTTP |
| RF05 | Persistir estado | Reabrir arquivo preserva empréstimo | teste de persistência |
| RNF01 | Integridade | Falha não persiste alteração parcial | teste de rollback |
| RNF02 | Validação | Dados e tamanhos inválidos têm resposta controlada | teste de validação HTTP |
| RNF03 | Isolamento local | Bind 127.0.0.1, Host permitido, SQL parametrizado | teste de Host e entrada literal |
| RNF04 | Portabilidade | Python padrão, sem serviço de banco externo | workflow de integração |
| RNF05 | Interface | Fluxo em desktop e mobile sem overflow da página | smoke de navegador |

Evidências executáveis: [testes de integração](./test_engenharia.py) e [smoke](./smoke_browser.py). RNF03 não substitui autenticação, TLS, segurança de produção ou revisão especializada.

## 2. Arquitetura

```mermaid
flowchart TD
    U[Operador local] --> W[HTML e JavaScript]
    W --> H[Adaptador HTTP]
    H --> S[ServicoBiblioteca]
    S --> D[Dominio VF04]
    S --> P[Porta Repositorio]
    M[RepositorioMemoria] -. implementa .-> P
    Q[RepositorioSQLite] -. implementa .-> P
    Q --> DB[(SQLite)]
    Q --> D
    M --> D
```

Dependências: a aplicação conhece o contrato de persistência, não a implementação SQLite. A composição ocorre na inicialização HTTP. As regras do domínio não importam HTTP ou SQL. A lista de tipos é explícita e exige alteração da aplicação/adaptador ao introduzir persistência de outro subtipo.

### Sequência de empréstimo

```mermaid
sequenceDiagram
    actor O as Operador
    participant H as HTTP
    participant S as Servico
    participant R as Repositorio
    participant D as Dominio
    O->>H: POST /api/emprestimos
    H->>S: dados validados
    S->>R: transacao(escrita=True)
    R->>D: reconstituir estado
    S->>D: emprestar
    alt Item disponível
        D-->>S: Emprestimo e vencimento
        S->>R: encerrar contexto
        R-->>S: Commit
        S-->>H: resultado
        H-->>O: 201
    else Item indisponível
        D-->>S: Conflito
        S->>R: exceção no contexto
        R-->>S: Rollback
        H-->>O: 409
    end
```

### Modelo relacional

```mermaid
erDiagram
    ITENS ||--o| EMPRESTIMOS : possui
    ITENS {
        string codigo PK
        string titulo
        string tipo
    }
    EMPRESTIMOS {
        string codigo PK,FK
        string leitor
        string inicio
        string vencimento
    }
```

A chave por item impede empréstimos ativos duplicados. O adaptador usa transação de escrita antes de reconstruir o estado e consulta parametrizada para gravações.

## 3. SOLID e padrões aplicados

- SRP: domínio define regras; serviço orquestra casos de uso; adaptador persiste; HTTP traduz entrada e status.
- OCP: Livro e Ebook fornecem prazo polimórfico sem alterar o método emprestar. Persistir um novo tipo exige extensão explícita do catálogo de tipos e esquema.
- LSP: qualquer implementação de Repositorio deve cumprir os mesmos testes de commit, rollback, leitura e estado.
- ISP: contrato pequeno de transação, sem obrigar o domínio a conhecer SQL.
- DIP: ServicoBiblioteca recebe uma porta; a composição injeta memória ou SQLite.
- Padrões: Repository/port-and-adapter, injeção de dependência pelo construtor, objetos de domínio imutáveis. Evitamos abstrações sem necessidade.

## 4. Decisões arquiteturais (ADRs)

| ADR | Decisão | Consequência |
|---|---|---|
| 001 | Reusar domínio Python VF04, manter Java original | Regra de prazo continua única no produto integrado; Java não recebeu API |
| 002 | SQLite local e memória como adaptadores | Sem serviço externo; snapshot simples, inadequado para dados volumosos |
| 003 | Usar HTTP padrão somente loopback | Instalação mínima, sem recursos de um servidor web de produção |
| 004 | Testar contratos com dois adaptadores | Regressões de comportamento são descobertas antes da integração |
| 005 | Interface web sem framework | Menos dependências; dados exibidos com textContent; sem SPA complexa |

## 5. Exercícios aplicados

1. Adicione requisito de pesquisa por título; escreva teste antes de implementar. Não altere código de empréstimo.
2. Desenhe a sequência de devolução e confirme o retorno 404 em uma devolução inexistente.
3. Projete histórico sem apagar os eventos de devolução; explique migração e integridade de dados.
4. Proponha autenticação e autorização antes de qualquer deploy real; modele papéis e ameaças.
5. Compare a implementação de memória e SQLite com testes de contrato; injete falha e prove rollback.

**Evidência de conclusão:** PR pequeno, requisito rastreável, diagrama coerente, teste que falha antes da mudança e funciona depois. Não considere o smoke visual prova de acessibilidade completa.

## 6. Critério de release

- [x] Código e documentação reproduzíveis.
- [x] Testes locais de domínio e integração aprovados.
- [ ] Confirmar CI no commit do PR (incluindo navegador).
- [ ] Revisar segurança e acessibilidade antes de disponibilizar externamente.
- [ ] Publicação e versão/tag de release — atividade separada, não executada automaticamente.

Veja [como rodar](./README.md).
