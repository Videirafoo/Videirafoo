import java.time.LocalDate;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

abstract class Item {
    private final String codigo;
    private final String titulo;

    Item(String codigo, String titulo) {
        this.codigo = Biblioteca.texto(codigo, "Código");
        this.titulo = Biblioteca.texto(titulo, "Título");
    }

    public final String codigo() { return codigo; }
    public final String titulo() { return titulo; }
    public abstract int prazoDias();
}

final class Livro extends Item {
    Livro(String codigo, String titulo) { super(codigo, titulo); }
    @Override public int prazoDias() { return 14; }
}

final class Ebook extends Item {
    Ebook(String codigo, String titulo) { super(codigo, titulo); }
    @Override public int prazoDias() { return 7; }
}

record Emprestimo(String codigo, String leitor, LocalDate inicio, LocalDate vencimento) {}

public final class Biblioteca {
    private final Map<String, Item> itens = new LinkedHashMap<>();
    private final Map<String, Emprestimo> ativos = new LinkedHashMap<>();

    static String texto(String valor, String campo) {
        if (valor == null || valor.isBlank()) {
            throw new IllegalArgumentException(campo + " obrigatório");
        }
        return valor.strip();
    }

    public void cadastrar(Item item) {
        if (item == null) throw new IllegalArgumentException("Informe um Item");
        if (itens.containsKey(item.codigo())) {
            throw new IllegalArgumentException("Código já cadastrado");
        }
        itens.put(item.codigo(), item);
    }

    public Emprestimo emprestar(String codigo, String leitor, LocalDate hoje) {
        codigo = texto(codigo, "Código");
        leitor = texto(leitor, "Leitor");
        if (hoje == null) throw new IllegalArgumentException("Data inválida");
        Item item = itens.get(codigo);
        if (item == null) throw new IllegalArgumentException("Item não cadastrado");
        if (ativos.containsKey(codigo)) throw new IllegalArgumentException("Item indisponível");
        Emprestimo e = new Emprestimo(codigo, leitor, hoje, hoje.plusDays(item.prazoDias()));
        ativos.put(codigo, e);
        return e;
    }

    public Emprestimo devolver(String codigo) {
        codigo = texto(codigo, "Código");
        if (!ativos.containsKey(codigo)) {
            throw new IllegalArgumentException("Empréstimo não encontrado");
        }
        return ativos.remove(codigo);
    }

    public List<Item> disponiveis() {
        return itens.values().stream().filter(i -> !ativos.containsKey(i.codigo())).toList();
    }

    public List<Emprestimo> ativos() {
        return List.copyOf(ativos.values());
    }
}
