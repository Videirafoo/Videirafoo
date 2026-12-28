import java.time.LocalDate;
import java.util.List;
import java.util.stream.Collectors;

public class Main {
    public static void main(String[] args) {
        Biblioteca b = new Biblioteca();
        b.cadastrar(new Livro("L1", "Lógica de programação"));
        b.cadastrar(new Ebook("E1", "Introdução a algoritmos"));
        LocalDate hoje = LocalDate.of(2027, 3, 1);
        for (String codigo : List.of("L1", "E1")) {
            Emprestimo e = b.emprestar(codigo, "Aluno", hoje);
            System.out.println(e.codigo() + ": vencimento " + e.vencimento());
        }
        b.devolver("L1");
        System.out.println("Disponíveis: " + b.disponiveis().stream()
                .map(Item::codigo).collect(Collectors.joining(", ")));
    }
}
