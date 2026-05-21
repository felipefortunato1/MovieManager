"""
services/auth.py
Lógica de negócio para autenticação e gerenciamento de usuários.
"""

from database.connection import execute_query, hash_password
from models.user import User
from typing import Optional, List


def login(login_str: str, password: str) -> Optional[User]:
    """
    Autentica um usuário pelo login e senha.
    :return: objeto User se autenticado, None caso contrário
    """
    hashed = hash_password(password)
    row = execute_query(
        "SELECT * FROM usuarios WHERE login = ? AND senha = ?",
        (login_str, hashed),
        fetch="one"
    )
    return User.from_row(row) if row else None


def get_all_users() -> List[User]:
    """Retorna todos os usuários cadastrados."""
    rows = execute_query("SELECT * FROM usuarios ORDER BY nome", fetch="all")
    return [User.from_row(r) for r in rows]


def get_user_by_id(user_id: int) -> Optional[User]:
    """Busca um usuário pelo ID."""
    row = execute_query("SELECT * FROM usuarios WHERE id = ?", (user_id,), fetch="one")
    return User.from_row(row) if row else None


def create_user(nome: str, login_str: str, password: str) -> int:
    """
    Cria um novo usuário no banco.
    :return: ID do novo usuário
    :raises: Exception se login já existir
    """
    hashed = hash_password(password)
    return execute_query(
        "INSERT INTO usuarios (nome, login, senha) VALUES (?, ?, ?)",
        (nome.strip(), login_str.strip(), hashed)
    )


def delete_user(user_id: int) -> None:
    """Remove um usuário pelo ID."""
    execute_query("DELETE FROM usuarios WHERE id = ?", (user_id,))


def login_exists(login_str: str) -> bool:
    """Verifica se um login já está cadastrado."""
    row = execute_query(
        "SELECT id FROM usuarios WHERE login = ?", (login_str,), fetch="one"
    )
    return row is not None


def count_users() -> int:
    """Retorna o total de usuários cadastrados."""
    row = execute_query("SELECT COUNT(*) as total FROM usuarios", fetch="one")
    return row["total"] if row else 0
