"""
models/category.py
Modelo de dados para Categorias.
"""

from dataclasses import dataclass


@dataclass
class Category:
    """Representa uma categoria de filmes."""
    id: int = None
    nome: str = ""

    @classmethod
    def from_row(cls, row) -> "Category":
        """Cria uma Category a partir de uma linha do SQLite."""
        if row is None:
            return None
        return cls(id=row["id"], nome=row["nome"])

    def to_dict(self) -> dict:
        """Converte a categoria em dicionário (para exportação JSON)."""
        return {"id": self.id, "nome": self.nome}
