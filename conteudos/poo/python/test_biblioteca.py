import unittest
from datetime import date, datetime
from dataclasses import FrozenInstanceError
from biblioteca import Biblioteca, Item, Livro, Ebook


class BibliotecaTest(unittest.TestCase):
    def setUp(self):
        self.b = Biblioteca()
        self.b.cadastrar(Livro("L1", "Lógica"))
        self.b.cadastrar(Ebook("E1", "Algoritmos"))
        self.hoje = date(2027, 3, 1)

    def test_prazos_polimorficos(self):
        self.assertEqual(self.b.emprestar("L1", "Ana", self.hoje).vencimento, date(2027, 3, 15))
        self.assertEqual(self.b.emprestar("E1", "Ana", self.hoje).vencimento, date(2027, 3, 8))

    def test_duplo_emprestimo(self):
        self.b.emprestar("L1", "Ana", self.hoje)
        with self.assertRaises(ValueError):
            self.b.emprestar("L1", "Bia", self.hoje)
        self.assertEqual(len(self.b.ativos()), 1)

    def test_devolver_e_reemprestar(self):
        e = self.b.emprestar("L1", "Ana", self.hoje)
        self.assertEqual(self.b.devolver("L1"), e)
        self.assertEqual([i.codigo for i in self.b.disponiveis()], ["L1", "E1"])
        self.assertEqual(self.b.emprestar("L1", "Bia", self.hoje).leitor, "Bia")

    def test_codigo_duplicado(self):
        with self.assertRaises(ValueError):
            self.b.cadastrar(Livro(" L1 ", "Outro"))
        self.assertEqual(len(self.b.disponiveis()), 2)

    def test_item_ausente(self):
        with self.assertRaises(ValueError):
            self.b.emprestar("X", "Ana", self.hoje)

    def test_devolucao_sem_emprestimo(self):
        with self.assertRaises(ValueError):
            self.b.devolver("L1")

    def test_entrada_invalida(self):
        for codigo, leitor, hoje in (("", "Ana", self.hoje), ("L1", " ", self.hoje),
                                     ("L1", "Ana", datetime.now())):
            with self.subTest(codigo=codigo, leitor=leitor):
                with self.assertRaises(ValueError):
                    self.b.emprestar(codigo, leitor, hoje)
        with self.assertRaises(ValueError):
            Livro(" ", "Título")
        with self.assertRaises(ValueError):
            Ebook("X", " ")
        with self.assertRaises(TypeError):
            self.b.cadastrar("inválido")
        self.assertEqual(len(self.b.ativos()), 0)

    def test_encapsulamento_e_snapshot(self):
        itens = self.b.disponiveis()
        self.b.emprestar("L1", "Ana", self.hoje)
        self.assertEqual(len(itens), 2)
        self.assertEqual(len(self.b.disponiveis()), 1)
        with self.assertRaises(FrozenInstanceError):
            itens[0].codigo = "X"
        with self.assertRaises(FrozenInstanceError):
            self.b.ativos()[0].leitor = "Bia"

    def test_classe_abstrata(self):
        with self.assertRaises(TypeError):
            Item("X", "Título")


if __name__ == "__main__":
    unittest.main()
