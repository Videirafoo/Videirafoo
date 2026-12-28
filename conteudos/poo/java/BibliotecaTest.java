import java.time.LocalDate;
import java.util.List;
import java.util.Objects;

public class BibliotecaTest {
    private static final LocalDate HOJE = LocalDate.of(2027, 3, 1);
    private static int aprovados = 0;

    private static Biblioteca biblioteca() {
        Biblioteca b = new Biblioteca();
        b.cadastrar(new Livro("L1", "Lógica"));
        b.cadastrar(new Ebook("E1", "Algoritmos"));
        return b;
    }

    private static void igual(Object esperado, Object atual) {
        if (!Objects.equals(esperado, atual)) {
            throw new AssertionError("Esperado " + esperado + ", recebido " + atual);
        }
    }

    private static void rejeita(Class<? extends RuntimeException> tipo, Runnable acao) {
        try { acao.run(); }
        catch (RuntimeException e) {
            if (tipo.isInstance(e)) return;
            throw e;
        }
        throw new AssertionError("Era esperado " + tipo.getSimpleName());
    }

    private static void testar(String nome, Runnable caso) {
        caso.run();
        aprovados++;
        System.out.println("PASS: " + nome);
    }

    public static void main(String[] args) {
        testar("prazos polimórficos", () -> {
            Biblioteca b = biblioteca();
            igual(LocalDate.of(2027, 3, 15), b.emprestar("L1", "Ana", HOJE).vencimento());
            igual(LocalDate.of(2027, 3, 8), b.emprestar("E1", "Ana", HOJE).vencimento());
        });
        testar("duplo empréstimo", () -> {
            Biblioteca b = biblioteca();
            b.emprestar("L1", "Ana", HOJE);
            rejeita(IllegalArgumentException.class, () -> b.emprestar("L1", "Bia", HOJE));
            igual(1, b.ativos().size());
        });
        testar("devolução e reempréstimo", () -> {
            Biblioteca b = biblioteca();
            Emprestimo e = b.emprestar("L1", "Ana", HOJE);
            igual(e, b.devolver("L1"));
            igual(List.of("L1", "E1"), b.disponiveis().stream().map(Item::codigo).toList());
            igual("Bia", b.emprestar("L1", "Bia", HOJE).leitor());
        });
        testar("código duplicado", () -> {
            Biblioteca b = biblioteca();
            rejeita(IllegalArgumentException.class, () -> b.cadastrar(new Livro(" L1 ", "Outro")));
            igual(2, b.disponiveis().size());
        });
        testar("item ausente", () -> rejeita(IllegalArgumentException.class,
                () -> biblioteca().emprestar("X", "Ana", HOJE)));
        testar("devolução sem empréstimo", () -> rejeita(IllegalArgumentException.class,
                () -> biblioteca().devolver("L1")));
        testar("entrada inválida", () -> {
            Biblioteca b = biblioteca();
            rejeita(IllegalArgumentException.class, () -> b.emprestar("", "Ana", HOJE));
            rejeita(IllegalArgumentException.class, () -> b.emprestar("L1", " ", HOJE));
            rejeita(IllegalArgumentException.class, () -> b.emprestar("L1", "Ana", null));
            rejeita(IllegalArgumentException.class, () -> new Livro(" ", "Título"));
            rejeita(IllegalArgumentException.class, () -> new Ebook("X", ""));
            rejeita(IllegalArgumentException.class, () -> b.cadastrar(null));
            igual(0, b.ativos().size());
        });
        testar("encapsulamento e snapshot", () -> {
            Biblioteca b = biblioteca();
            List<Item> itens = b.disponiveis();
            b.emprestar("L1", "Ana", HOJE);
            igual(2, itens.size());
            igual(1, b.disponiveis().size());
            rejeita(UnsupportedOperationException.class, () -> itens.clear());
            rejeita(UnsupportedOperationException.class, () -> b.ativos().clear());
        });
        testar("classe abstrata", () -> {
            igual(true, java.lang.reflect.Modifier.isAbstract(Item.class.getModifiers()));
        });
        System.out.println(aprovados + " casos PASS");
    }
}
