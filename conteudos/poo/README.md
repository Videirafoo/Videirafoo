# VF04 — Programação orientada a objetos em Python e Java

## Objetivo

Aprender a modelar o mesmo problema em duas linguagens, sem copiar sintaxe mecanicamente. Os dois projetos implementam uma biblioteca em memória: cadastro, empréstimo, devolução, disponibilidade e prazo.

Pré-requisitos: funções, listas, dicionários e condicionais. Revise a [trilha Python](../python-para-iniciantes) e o [guia de estudos](../../GUIA_DE_ESTUDOS.md).

## Conceitos

| Conceito | Python | Java |
|---|---|---|
| Classe e objeto | `Livro("L1", "Lógica")` | `new Livro("L1", "Lógica")` |
| Encapsulamento | convenção `_itens`, tuplas e dataclasses frozen | campos private, final, listas imutáveis |
| Abstração | ABC e abstractmethod | abstract class e abstract method |
| Herança | Livro(Item) e Ebook(Item) | extends Item |
| Polimorfismo | item.prazo_dias() | item.prazoDias() |
| Composição | Biblioteca contém itens e empréstimos | Biblioteca contém mapas de itens e empréstimos |
| Tratamento de erro | ValueError e TypeError | IllegalArgumentException |

Encapsulamento em Python por convenção não é um bloqueio de segurança: código externo ainda pode acessar atributos internos. A API pública oferece snapshots e objetos congelados para evitar mutações acidentais. Java usa modificadores de acesso, final e record. Nenhuma das versões é um sistema de autenticação.

```mermaid
classDiagram
    Item <|-- Livro
    Item <|-- Ebook
    Biblioteca *-- Item
    Biblioteca *-- Emprestimo
    class Item {
      +codigo
      +titulo
      +prazoDias()
    }
    class Biblioteca {
      +cadastrar(item)
      +emprestar(codigo, leitor, data)
      +devolver(codigo)
      +disponiveis()
      +ativos()
    }
    class Emprestimo {
      +codigo
      +leitor
      +inicio
      +vencimento
    }
```

O diagrama mostra as responsabilidades compartilhadas; nomes de métodos variam conforme a linguagem.

## Regras da biblioteca

- Código e título não podem ser vazios; códigos duplicados são rejeitados.
- Um item permite um empréstimo ativo por vez, inclusive ebook (simplificação pedagógica).
- Livro físico vence em 14 dias; ebook em 7 dias. A data é fornecida pelo chamador.
- Não existem multas, autenticação, banco, persistência nem controle concorrente nesta versão.
- A devolução libera o item; empréstimo ou devolução inválida não deve alterar o estado.

## Código e execução no VS Code

Python 3.12 e JDK 21 são as versões de referência. Não há dependências de terceiros no domínio. Abra o clone no VS Code:

```bash
git clone https://github.com/Videirafoo/Videirafoo.git
cd Videirafoo
code .
```

Python (no terminal, a partir da raiz):

```bash
python conteudos/poo/python/main.py
python -m unittest discover -s conteudos/poo/python -v
```

Java (a partir da raiz, com JDK completo no PATH; funciona em Bash e PowerShell):

```bash
javac -encoding UTF-8 -d conteudos/poo/java/out conteudos/poo/java/Biblioteca.java conteudos/poo/java/Main.java conteudos/poo/java/BibliotecaTest.java
java -cp conteudos/poo/java/out Main
java -cp conteudos/poo/java/out BibliotecaTest
```

Saída esperada nas duas versões:

```text
L1: vencimento 2027-03-15
E1: vencimento 2027-03-08
Disponíveis: L1
```

| Projeto | Implementação | Programa | Testes |
|---|---|---|---|
| Python | [biblioteca.py](./python/biblioteca.py) | [main.py](./python/main.py) | [test_biblioteca.py](./python/test_biblioteca.py) |
| Java | [Biblioteca.java](./java/Biblioteca.java) | [Main.java](./java/Main.java) | [BibliotecaTest.java](./java/BibliotecaTest.java) |

O runner Java usa verificações explícitas que falham com AssertionError, sem depender de `-ea` ou bibliotecas externas. A CI usa Java 21 e Python 3.12, roda as duas suítes e compara a saída das demonstrações.

## Progressão

1. Classes e objetos.
2. Encapsulamento e invariantes.
3. Abstração e herança.
4. Polimorfismo sem condicionais por tipo.
5. Composição e testes de regras.
6. Extensão autônoma — novo tipo com prazo de 3 dias.

Siga os [exercícios guiados e soluções comentadas](./EXERCICIOS.md). Para concluir, implemente a extensão em ambas as linguagens e demonstre testes verdes.

## Fontes oficiais

- [Tutorial de classes do Python](https://docs.python.org/3/tutorial/classes.html).
- [Documentação de ABC](https://docs.python.org/3/library/abc.html).
- [Aprender Java](https://dev.java/learn/).

Próximo passo: requisitos, UML, decisões arquiteturais e testes de aceitação na VF05.
