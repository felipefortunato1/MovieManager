"""
services/category_service.py
Lógica de negócio para gerenciamento de categorias.
"""

from database.connection import execute_query
from models.category import Category
from typing import Optional, List


def get_all_categories() -> List[Category]:
    """Retorna todas as categorias em ordem alfabética."""
    rows = execute_query("SELECT * FROM categorias ORDER BY nome", fetch="all")
    return [Category.from_row(r) for r in rows]


def get_category_by_id(cat_id: int) -> Optional[Category]:
    """Busca uma categoria pelo ID."""
    row = execute_query("SELECT * FROM categorias WHERE id = ?", (cat_id,), fetch="one")
    return Category.from_row(row) if row else None


def get_category_by_name(name: str) -> Optional[Category]:
    """Busca uma categoria pelo nome (exato)."""
    row = execute_query(
        "SELECT * FROM categorias WHERE nome = ?", (name.strip(),), fetch="one"
    )
    return Category.from_row(row) if row else None


def create_category(nome: str) -> int:
    """
    Cria uma nova categoria.
    :return: ID da nova categoria
    :raises: Exception se nome já existir
    """
    return execute_query(
        "INSERT INTO categorias (nome) VALUES (?)", (nome.strip(),)
    )


def update_category(cat_id: int, novo_nome: str) -> None:
    """Atualiza o nome de uma categoria."""
    execute_query(
        "UPDATE categorias SET nome = ? WHERE id = ?",
        (novo_nome.strip(), cat_id)
    )


def delete_category(cat_id: int) -> None:
    """Remove uma categoria pelo ID."""
    execute_query("DELETE FROM categorias WHERE id = ?", (cat_id,))


def get_or_create_category(nome: str) -> int:
    """
    Busca uma categoria pelo nome, ou cria caso não exista.
    :return: ID da categoria encontrada ou criada
    """
    cat = get_category_by_name(nome)
    if cat:
        return cat.id
    return create_category(nome)


def category_name_exists(nome: str, exclude_id: int = None) -> bool:
    """Verifica se o nome de categoria já existe (excluindo ID opcional)."""
    if exclude_id:
        row = execute_query(
            "SELECT id FROM categorias WHERE nome = ? AND id != ?",
            (nome.strip(), exclude_id), fetch="one"
        )
    else:
        row = execute_query(
            "SELECT id FROM categorias WHERE nome = ?",
            (nome.strip(),), fetch="one"
        )
    return row is not None


def count_categories() -> int:
    """Retorna o total de categorias cadastradas."""
    row = execute_query("SELECT COUNT(*) as total FROM categorias", fetch="one")
    return row["total"] if row else 0
