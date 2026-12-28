import concurrent.futures
import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from conteudos.engenharia.api import criar_servidor
from conteudos.engenharia.repositorios import RepositorioMemoria, RepositorioSQLite
from conteudos.engenharia.servico import ServicoBiblioteca
from conteudos.poo.python.biblioteca import Livro, ConflitoBiblioteca, ItemNaoEncontrado


class ContratoRepositorio:
    def test_fluxo_completo(self):
        s = ServicoBiblioteca(self.repo)
        s.cadastrar("L1", "Lógica", "livro")
        s.cadastrar("E1", "Algoritmos", "ebook")
        self.assertEqual(s.emprestar("L1", "Ana", "2027-03-01")["vencimento"], "2027-03-15")
        self.assertEqual(s.emprestar("E1", "Ana", "2027-03-01")["vencimento"], "2027-03-08")
        self.assertFalse(s.estado()["itens"][0]["disponivel"])
        s.devolver("L1")
        self.assertTrue(s.estado()["itens"][0]["disponivel"])
        self.assertEqual(s.emprestar("L1", "Bia", "2027-03-02")["leitor"], "Bia")

    def test_rollback_em_excecao(self):
        with self.assertRaises(RuntimeError):
            with self.repo.transacao(escrita=True) as b:
                b.cadastrar(Livro("X", "Não persiste"))
                raise RuntimeError("simular falha")
        self.assertEqual(ServicoBiblioteca(self.repo).estado()["itens"], [])

    def test_leitura_nao_persiste_mutacao(self):
        with self.repo.transacao() as b:
            b.cadastrar(Livro("X", "Somente snapshot"))
        self.assertEqual(ServicoBiblioteca(self.repo).estado()["itens"], [])

    def test_conflito_e_ausencia(self):
        s = ServicoBiblioteca(self.repo)
        s.cadastrar("L1", "Lógica", "livro")
        with self.assertRaises(ConflitoBiblioteca):
            s.cadastrar("L1", "Outro", "ebook")
        with self.assertRaises(ItemNaoEncontrado):
            s.emprestar("X", "Ana", "2027-03-01")
        s.emprestar("L1", "Ana", "2027-03-01")
        with self.assertRaises(ConflitoBiblioteca):
            s.emprestar("L1", "Bia", "2027-03-02")
        self.assertEqual(s.estado()["emprestimos"][0]["leitor"], "Ana")
        s.devolver("L1")
        with self.assertRaises(ItemNaoEncontrado):
            s.devolver("L1")

    def test_validacao_entrada(self):
        s = ServicoBiblioteca(self.repo)
        for codigo, titulo, tipo in [("", "L", "livro"), ("x"*41,"L","ebook"), ("L1"," ", "livro"),
                                     ("L1", "L", []), ("L1", "L", "revista")]:
            with self.assertRaises(ValueError):
                s.cadastrar(codigo, titulo, tipo)
        s.cadastrar("L1", "Lógica", "livro")
        for data in ["2027-02-30", "20270301", None, "9999-12-31"]:
            with self.assertRaises(ValueError):
                s.emprestar("L1", "Ana", data)
        self.assertEqual(s.estado()["emprestimos"], [])

    def test_injecao_e_tratamento_literal(self):
        s = ServicoBiblioteca(self.repo)
        titulo = "x'); DROP TABLE itens; -- <script>"
        s.cadastrar("X", titulo, "livro")
        self.assertEqual(s.estado()["itens"][0]["titulo"], titulo)


class MemoriaTest(ContratoRepositorio, unittest.TestCase):
    def setUp(self):
        self.repo = RepositorioMemoria()


class SQLiteTest(ContratoRepositorio, unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.caminho = Path(tmp.name) / "teste.sqlite3"
        self.repo = RepositorioSQLite(self.caminho)

    def test_persistencia_entre_instancias(self):
        s = ServicoBiblioteca(self.repo)
        s.cadastrar("E1", "Dados", "ebook")
        s.emprestar("E1", "Ana", "2027-03-01")
        novo = ServicoBiblioteca(RepositorioSQLite(self.caminho))
        self.assertEqual(novo.estado(), s.estado())

    def test_concorrencia_um_emprestimo(self):
        s = ServicoBiblioteca(self.repo)
        s.cadastrar("L1", "Lógica", "livro")
        barreira = threading.Barrier(2)
        def tentativa(leitor):
            barreira.wait(timeout=5)
            try:
                s.emprestar("L1", leitor, "2027-03-01")
                return "ok"
            except ConflitoBiblioteca:
                return "conflito"
        with concurrent.futures.ThreadPoolExecutor(2) as executor:
            self.assertCountEqual(executor.map(tentativa, ["Ana", "Bia"]), ["ok", "conflito"])
        self.assertEqual(len(s.estado()["emprestimos"]), 1)


class HTTPTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.server = criar_servidor(ServicoBiblioteca(
            RepositorioSQLite(Path(tmp.name) / "http.sqlite3")), 0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.fechar)
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def fechar(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)

    def req(self, path, data=None, raw=None, headers=None, method=None):
        corpo = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
        h = {"Content-Type": "application/json"} if corpo is not None else {}
        h.update(headers or {})
        req = Request(self.base + path, data=corpo, headers=h, method=method)
        try:
            resposta = urlopen(req, timeout=5)
        except HTTPError as exc:
            resposta = exc
        with resposta:
            conteudo = resposta.read()
            if resposta.headers.get_content_type() == "application/json":
                conteudo = json.loads(conteudo)
            return resposta.status if hasattr(resposta, "status") else resposta.code, conteudo

    def test_fluxo_http(self):
        self.assertEqual(self.req("/api/itens", {"codigo":"L1","titulo":"Lógica","tipo":"livro"})[0], 201)
        self.assertEqual(self.req("/api/itens", {"codigo":"L1","titulo":"Lógica","tipo":"livro"})[0], 409)
        self.assertEqual(self.req("/api/emprestimos", {"codigo":"X","leitor":"Ana","inicio":"2027-03-01"})[0], 404)
        status, e = self.req("/api/emprestimos", {"codigo":"L1","leitor":"Ana","inicio":"2027-03-01"})
        self.assertEqual(status, 201)
        self.assertEqual(e["vencimento"], "2027-03-15")
        self.assertEqual(self.req("/api/estado")[1]["itens"][0]["disponivel"], False)
        self.assertEqual(self.req("/api/devolucoes", {"codigo":"L1"})[0], 200)
        self.assertEqual(self.req("/api/devolucoes", {"codigo":"L1"})[0], 404)
        self.assertEqual(self.req("/api/estado")[1]["itens"][0]["disponivel"], True)

    def test_validacao_http(self):
        self.assertEqual(self.req("/api/itens", raw=b"{")[0], 400)
        self.assertEqual(self.req("/api/itens", {"codigo":"X"})[0], 422)
        self.assertEqual(self.req("/api/itens", raw=b"{}",
                                  headers={"Content-Type":"text/plain"})[0], 415)
        self.assertEqual(self.req("/api/itens", raw=b"x"*8193)[0], 413)
        self.assertEqual(self.req("/nao-existe")[0], 404)

    def test_host_e_assets(self):
        self.assertEqual(self.req("/api/estado", headers={"Host":"evil.example"})[0], 403)
        self.assertEqual(self.req("/healthz")[0], 200)
        self.assertIn(b"Biblioteca acad", self.req("/")[1])
        self.assertIn(b"fetch(", self.req("/app.js")[1])


if __name__ == "__main__":
    unittest.main()
