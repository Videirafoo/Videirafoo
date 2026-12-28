"""Porta de persistência e catálogo de tipos oferecidos pela aplicação."""
from contextlib import AbstractContextManager
from typing import Protocol
from conteudos.poo.python.biblioteca import Biblioteca, Livro, Ebook

TIPOS = {"livro": Livro, "ebook": Ebook}


def tipo_item(item):
    for nome, classe in TIPOS.items():
        if type(item) is classe:
            return nome
    raise ValueError("Tipo de item não suportado pela aplicação")


class Repositorio(Protocol):
    def transacao(self, escrita: bool = False) -> AbstractContextManager[Biblioteca]: ...
