"""Porta de persistência e adaptadores: VF05/VF06."""
from contextlib import contextmanager, closing
from copy import deepcopy
from datetime import date
from pathlib import Path
from threading import RLock
import sqlite3

from conteudos.poo.python.biblioteca import Biblioteca
from .contratos import TIPOS, tipo_item


class RepositorioMemoria:
    def __init__(self):
        self._biblioteca = Biblioteca()
        self._lock = RLock()

    @contextmanager
    def transacao(self, escrita=False):
        with self._lock:
            copia = deepcopy(self._biblioteca)
            yield copia
            if escrita:
                self._biblioteca = deepcopy(copia)


class RepositorioSQLite:
    """Uma conexão por operação. Snapshot pequeno, não um ORM de produção."""
    def __init__(self, caminho):
        if str(caminho) == ":memory:":
            raise ValueError("Escolha arquivo SQLite; conexões são independentes")
        self.caminho = Path(caminho).resolve()
        with closing(self._conectar()) as con, con:
            con.executescript("""
                CREATE TABLE IF NOT EXISTS itens (
                    codigo TEXT PRIMARY KEY NOT NULL,
                    titulo TEXT NOT NULL,
                    tipo TEXT NOT NULL CHECK(tipo IN ('livro', 'ebook'))
                );
                CREATE TABLE IF NOT EXISTS emprestimos (
                    codigo TEXT PRIMARY KEY NOT NULL REFERENCES itens(codigo),
                    leitor TEXT NOT NULL,
                    inicio TEXT NOT NULL,
                    vencimento TEXT NOT NULL
                );
            """)

    def _conectar(self):
        con = sqlite3.connect(self.caminho, timeout=5)
        con.execute("PRAGMA foreign_keys = ON")
        return con

    @contextmanager
    def transacao(self, escrita=False):
        with closing(self._conectar()) as con, con:
            con.execute("BEGIN IMMEDIATE" if escrita else "BEGIN")
            b = Biblioteca()
            for codigo, titulo, tipo in con.execute(
                    "SELECT codigo, titulo, tipo FROM itens ORDER BY rowid"):
                b.cadastrar(TIPOS[tipo](codigo, titulo))
            for codigo, leitor, inicio, vencimento in con.execute(
                    "SELECT codigo, leitor, inicio, vencimento FROM emprestimos ORDER BY rowid"):
                e = b.emprestar(codigo, leitor, date.fromisoformat(inicio))
                if e.vencimento.isoformat() != vencimento:
                    raise RuntimeError("Prazo persistido incompatível com domínio")
            yield b
            if escrita:
                # Snapshot de estudo: transação inteira ou nenhuma alteração.
                con.execute("DELETE FROM emprestimos")
                con.execute("DELETE FROM itens")
                con.executemany("INSERT INTO itens VALUES (?, ?, ?)", [
                    (i.codigo, i.titulo, tipo_item(i)) for i in b.catalogo()
                ])
                con.executemany("INSERT INTO emprestimos VALUES (?, ?, ?, ?)", [
                    (e.codigo, e.leitor, e.inicio.isoformat(), e.vencimento.isoformat())
                    for e in b.ativos()
                ])
