# Exercícios VF04 — POO em duas linguagens

Em cada etapa, execute, explique, modifique, teste e registre uma evidência. Tente primeiro sem consultar as soluções.

## 1. Classes, objetos e estado

**Objetivo:** diferenciar classe de instância. Instancie dois livros com códigos distintos, cadastre ambos e liste os disponíveis.

**Desafio:** tente cadastrar o mesmo código com outro título. Antecipe a resposta.

**Solução comentada:** cada construtor cria uma instância; cadastrar verifica a chave antes de escrever no mapa. Dois títulos iguais são permitidos se os códigos forem diferentes.

**Erro comum:** confundir o nome da classe com o objeto ou usar título como identificador.

**Evidência:** execute o caso de código duplicado e explique por que o catálogo continua intacto.

## 2. Encapsulamento

**Objetivo:** manter as regras dentro da classe que controla o estado. Empreste um livro pela API pública e observe os disponíveis.

**Desafio:** guarde o resultado de disponíveis antes do empréstimo; veja que não muda depois.

**Solução comentada:** uma tupla em Python e uma lista não modificável em Java são snapshots, não referências à coleção interna. Objetos do domínio têm dados imutáveis; a biblioteca controla a transição.

**Erro comum:** alterar diretamente um mapa interno ou expor uma coleção mutável.

**Evidência:** escreva um teste mostrando que a consulta anterior continua igual.

## 3. Abstração e herança

**Objetivo:** entender um contrato comum. Leia Item, Livro e Ebook. Tente criar uma instância de Item diretamente: Python e Java não permitem instanciar a classe abstrata.

**Desafio:** explique quais dados são comuns e quais comportamentos variam.

**Solução comentada:** código e título pertencem a Item; cada subtipo define seu prazo. Herança não é necessária para toda relação: Biblioteca contém itens em vez de herdar de Item.

**Erro comum:** criar classes sem relação de substituição.

**Evidência:** execute o teste de abstração e desenhe a relação Item → Livro/Ebook.

## 4. Polimorfismo

**Objetivo:** escolher comportamento pelo objeto, não por uma cadeia de if por tipo. Empreste ambos em 1 de março de 2027.

**Desafio:** calcule os dois vencimentos antes de executar.

**Solução comentada:** Livro adiciona 14 dias (15/03); Ebook adiciona 7 dias (08/03). O serviço chama o método do objeto através da abstração.

**Erro comum:** repetir regras em Biblioteca usando testes de tipo.

**Evidência:** mantenha o teste de prazos verdes sem modificar o método emprestar.

## 5. Composição e testes

**Objetivo:** manter catálogo e empréstimos relacionados, mas independentes do programa de terminal.

**Desafio:** empreste um livro, tente emprestá-lo novamente, devolva e empreste a outro leitor.

**Solução comentada:** o mapa de ativos tem uma entrada por código; a devolução remove a entrada, não o item. Testes confirmam o erro e também o estado depois dele.

**Erro comum:** excluir o item do catálogo durante a devolução ou testar somente o caminho feliz.

**Evidência:** escreva um caso adicional de devolução repetida.

## 6. Desafio integrador — Revista

**Objetivo:** adicionar comportamento sem alterar a lógica central. Crie Revista com prazo de 3 dias nas duas versões.

**Critérios:** classe implementa o contrato Item, empréstimo em 01/03 vence 04/03, itens anteriores conservam regras e todos os testes passam. Não altere Biblioteca para reconhecer Revista explicitamente.

### Solução mínima (consulte após tentar)

Python — acrescente ao módulo de domínio:

```python
class Revista(Item):
    def prazo_dias(self) -> int:
        return 3
```

Java — acrescente ao arquivo de domínio, como classe sem modificador public:

```java
final class Revista extends Item {
    Revista(String codigo, String titulo) {
        super(codigo, titulo);
    }
    @Override public int prazoDias() {
        return 3;
    }
}
```

Adicione um teste de prazo novo em cada linguagem, usando a biblioteca sem condições extras. A solução é uma proposta de extensão; o código base não inclui Revista.

**Evidência final:** mostre a alteração, os testes e uma explicação de quais responsabilidades foram preservadas. Siga para o [próximo bloco no roadmap](../../ROADMAP.md).
