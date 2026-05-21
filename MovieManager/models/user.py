"""
models/user.py
Modelo de dados para Usuários.
"""

from dataclasses import dataclass


@dataclass
class User:
    """Representa um usuário do sistema."""
    id: int = None
    nome: str = ""
    login: str = ""
    senha: str = ""  # Sempre armazenado como hash SHA-256

    @classmethod
    def from_row(cls, row) -> "User":
        """Cria um User a partir de uma linha do SQLite (sqlite3.Row)."""
        if row is None:
            return None
        return cls(
            id=row["id"],
            nome=row["nome"],
            login=row["login"],
            senha=row["senha"]
        )

    def to_dict(self) -> dict:
        """Converte o usuário em dicionário (para exportação JSON)."""
        return {
            "id": self.id,
            "nome": self.nome,
            "login": self.login,
            "senha": self.senha
        }
