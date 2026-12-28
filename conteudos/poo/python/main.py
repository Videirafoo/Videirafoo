from datetime import date
from biblioteca import Biblioteca, Livro, Ebook


def main():
    biblioteca = Biblioteca()
    biblioteca.cadastrar(Livro("L1", "Lógica de programação"))
    biblioteca.cadastrar(Ebook("E1", "Introdução a algoritmos"))
    hoje = date(2027, 3, 1)  # Data fixa: exemplo reproduzível.
    for codigo in ("L1", "E1"):
        e = biblioteca.emprestar(codigo, "Aluno", hoje)
        print(f"{e.codigo}: vencimento {e.vencimento.isoformat()}")
    biblioteca.devolver("L1")
    print("Disponíveis:", ", ".join(i.codigo for i in biblioteca.disponiveis()))


if __name__ == "__main__":
    main()
