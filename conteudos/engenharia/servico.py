"""Casos de uso independentes de HTTP e SQLite."""
from datetime import date
from conteudos.poo.python.biblioteca import texto
from .contratos import Repositorio, TIPOS, tipo_item


def campo(valor, nome, limite):
    valor = texto(valor, nome)
    if len(valor) > limite:
        raise ValueError(f"{nome}: máximo de {limite} caracteres")
    return valor


def dados_emprestimo(e):
    return {"codigo": e.codigo, "leitor": e.leitor,
            "inicio": e.inicio.isoformat(), "vencimento": e.vencimento.isoformat()}


class ServicoBiblioteca:
    def __init__(self, repositorio: Repositorio):
        self.repo = repositorio

    def cadastrar(self, codigo, titulo, tipo):
        codigo = campo(codigo, "Código", 40)
        titulo = campo(titulo, "Título", 120)
        if not isinstance(tipo, str) or tipo not in TIPOS:
            raise ValueError("Tipo deve ser livro ou ebook")
        with self.repo.transacao(escrita=True) as b:
            b.cadastrar(TIPOS[tipo](codigo, titulo))
        return {"codigo": codigo, "titulo": titulo, "tipo": tipo}

    def emprestar(self, codigo, leitor, inicio):
        codigo = campo(codigo, "Código", 40)
        leitor = campo(leitor, "Leitor", 120)
        try:
            if not isinstance(inicio, str):
                raise ValueError("Data inválida")
            dia = date.fromisoformat(inicio)
            if dia.isoformat() != inicio:
                raise ValueError("Data inválida")
        except ValueError as exc:
            raise ValueError("Data deve ser YYYY-MM-DD válida") from exc
        with self.repo.transacao(escrita=True) as b:
            try:
                e = b.emprestar(codigo, leitor, dia)
            except OverflowError as exc:
                raise ValueError("Data excede o limite de calendário") from exc
            return dados_emprestimo(e)

    def devolver(self, codigo):
        codigo = campo(codigo, "Código", 40)
        with self.repo.transacao(escrita=True) as b:
            return dados_emprestimo(b.devolver(codigo))

    def estado(self):
        with self.repo.transacao() as b:
            ativos = {e.codigo: dados_emprestimo(e) for e in b.ativos()}
            return {"itens": [
                {"codigo": i.codigo, "titulo": i.titulo, "tipo": tipo_item(i),
                 "disponivel": i.codigo not in ativos}
                for i in b.catalogo()
            ], "emprestimos": list(ativos.values())}
