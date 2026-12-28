"""Biblioteca didática: domínio em memória, sem serviços externos."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, timedelta


def texto(valor: str, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{campo} obrigatório")
    return valor.strip()


@dataclass(frozen=True)
class Item(ABC):
    codigo: str
    titulo: str

    def __post_init__(self):
        object.__setattr__(self, "codigo", texto(self.codigo, "Código"))
        object.__setattr__(self, "titulo", texto(self.titulo, "Título"))

    @abstractmethod
    def prazo_dias(self) -> int:
        """Cada tipo define o próprio prazo."""


class Livro(Item):
    def prazo_dias(self) -> int:
        return 14


class Ebook(Item):
    def prazo_dias(self) -> int:
        return 7


@dataclass(frozen=True)
class Emprestimo:
    codigo: str
    leitor: str
    inicio: date
    vencimento: date


class Biblioteca:
    """Compõe itens e empréstimos; protege as regras pela API pública."""

    def __init__(self):
        self._itens: dict[str, Item] = {}
        self._ativos: dict[str, Emprestimo] = {}

    def cadastrar(self, item: Item) -> None:
        if not isinstance(item, Item):
            raise TypeError("Informe um Item")
        if item.codigo in self._itens:
            raise ValueError("Código já cadastrado")
        self._itens[item.codigo] = item

    def emprestar(self, codigo: str, leitor: str, hoje: date) -> Emprestimo:
        codigo = texto(codigo, "Código")
        leitor = texto(leitor, "Leitor")
        if type(hoje) is not date:
            raise ValueError("Data inválida")
        if codigo not in self._itens:
            raise ValueError("Item não cadastrado")
        if codigo in self._ativos:
            raise ValueError("Item indisponível")
        item = self._itens[codigo]
        emprestimo = Emprestimo(codigo, leitor, hoje,
                                 hoje + timedelta(days=item.prazo_dias()))
        self._ativos[codigo] = emprestimo
        return emprestimo

    def devolver(self, codigo: str) -> Emprestimo:
        codigo = texto(codigo, "Código")
        if codigo not in self._ativos:
            raise ValueError("Empréstimo não encontrado")
        return self._ativos.pop(codigo)

    def disponiveis(self) -> tuple[Item, ...]:
        return tuple(item for codigo, item in self._itens.items()
                     if codigo not in self._ativos)

    def ativos(self) -> tuple[Emprestimo, ...]:
        return tuple(self._ativos.values())
