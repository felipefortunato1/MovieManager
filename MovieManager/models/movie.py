"""
models/movie.py
Modelo de dados para Filmes/Séries.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Movie:
    """Representa um filme ou série no sistema."""
    id: int = None
    titulo: str = ""
    categoria_id: Optional[int] = None
    categoria_nome: Optional[str] = None  # Campo auxiliar (JOIN)
    ano: str = ""
    genero: str = ""
    imdb: str = ""
    descricao: str = ""

    @classmethod
    def from_row(cls, row) -> "Movie":
        """Cria um Movie a partir de uma linha do SQLite."""
        if row is None:
            return None
        keys = row.keys()
        return cls(
            id=row["id"],
            titulo=row["titulo"],
            categoria_id=row["categoria_id"],
            categoria_nome=row["categoria_nome"] if "categoria_nome" in keys else None,
            ano=row["ano"] or "",
            genero=row["genero"] or "",
            imdb=row["imdb"] or "",
            descricao=row["descricao"] or ""
        )

    def to_dict(self) -> dict:
        """Converte o filme em dicionário (para exportação JSON)."""
        return {
            "id": self.id,
            "titulo": self.titulo,
            "categoria_id": self.categoria_id,
            "categoria_nome": self.categoria_nome,
            "ano": self.ano,
            "genero": self.genero,
            "imdb": self.imdb,
            "descricao": self.descricao
        }
