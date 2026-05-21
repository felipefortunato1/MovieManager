"""
services/movie_service.py
Lógica de negócio para gerenciamento de filmes.
"""

from database.connection import execute_query
from models.movie import Movie
from typing import Optional, List


def get_all_movies() -> List[Movie]:
    """Retorna todos os filmes com o nome da categoria (JOIN)."""
    rows = execute_query("""
        SELECT f.*, c.nome AS categoria_nome
        FROM filmes f
        LEFT JOIN categorias c ON f.categoria_id = c.id
        ORDER BY f.titulo
    """, fetch="all")
    return [Movie.from_row(r) for r in rows]


def get_movie_by_id(movie_id: int) -> Optional[Movie]:
    """Busca um filme pelo ID com nome da categoria."""
    row = execute_query("""
        SELECT f.*, c.nome AS categoria_nome
        FROM filmes f
        LEFT JOIN categorias c ON f.categoria_id = c.id
        WHERE f.id = ?
    """, (movie_id,), fetch="one")
    return Movie.from_row(row) if row else None


def search_movies(query: str) -> List[Movie]:
    """
    Pesquisa filmes cujo título contenha o texto fornecido.
    :param query: texto a pesquisar no título
    """
    rows = execute_query("""
        SELECT f.*, c.nome AS categoria_nome
        FROM filmes f
        LEFT JOIN categorias c ON f.categoria_id = c.id
        WHERE f.titulo LIKE ?
        ORDER BY f.titulo
    """, (f"%{query}%",), fetch="all")
    return [Movie.from_row(r) for r in rows]


def create_movie(titulo: str, categoria_id: int, ano: str = "",
                 genero: str = "", imdb: str = "", descricao: str = "") -> int:
    """
    Insere um novo filme.
    :return: ID do novo filme
    """
    return execute_query(
        """INSERT INTO filmes (titulo, categoria_id, ano, genero, imdb, descricao)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (titulo.strip(), categoria_id, ano.strip(), genero.strip(),
         imdb.strip(), descricao.strip())
    )


def update_movie(movie_id: int, titulo: str, categoria_id: int,
                 ano: str = "", genero: str = "", imdb: str = "",
                 descricao: str = "") -> None:
    """Atualiza os dados de um filme."""
    execute_query(
        """UPDATE filmes
           SET titulo=?, categoria_id=?, ano=?, genero=?, imdb=?, descricao=?
           WHERE id=?""",
        (titulo.strip(), categoria_id, ano.strip(), genero.strip(),
         imdb.strip(), descricao.strip(), movie_id)
    )


def delete_movie(movie_id: int) -> None:
    """Remove um filme pelo ID."""
    execute_query("DELETE FROM filmes WHERE id = ?", (movie_id,))


def count_movies() -> int:
    """Retorna o total de filmes cadastrados."""
    row = execute_query("SELECT COUNT(*) as total FROM filmes", fetch="one")
    return row["total"] if row else 0
