"""
database/connection.py
Gerencia a conexão com o banco de dados SQLite e a inicialização das tabelas.
"""

import sqlite3
import hashlib
import os

# Caminho do banco de dados (criado na pasta do projeto)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "movies.db")


def get_connection():
    """Retorna uma conexão com o banco de dados SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas por nome
    conn.execute("PRAGMA foreign_keys = ON")  # Ativa chaves estrangeiras
    return conn


def hash_password(password: str) -> str:
    """Retorna o hash SHA-256 de uma senha."""
    return hashlib.sha256(password.encode()).hexdigest()


def init_database():
    """
    Inicializa o banco de dados criando as tabelas necessárias
    e inserindo dados padrão (admin, categorias básicas).
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ----- Tabela de Usuários -----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            nome  TEXT    NOT NULL,
            login TEXT    UNIQUE NOT NULL,
            senha TEXT    NOT NULL
        )
    """)

    # ----- Tabela de Categorias -----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE NOT NULL
        )
    """)

    # ----- Tabela de Filmes -----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS filmes (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo       TEXT    NOT NULL,
            categoria_id INTEGER REFERENCES categorias(id) ON DELETE SET NULL,
            ano          TEXT,
            genero       TEXT,
            imdb         TEXT,
            descricao    TEXT
        )
    """)

    # ----- Usuário admin padrão -----
    cursor.execute("""
        INSERT OR IGNORE INTO usuarios (nome, login, senha)
        VALUES (?, ?, ?)
    """, ("Administrador", "admin", hash_password("admin")))

    # ----- Categorias padrão -----
    categorias_padrao = [
        "Ação", "Aventura", "Comédia", "Drama", "Ficção Científica",
        "Terror", "Romance", "Animação", "Documentário", "Série", "Suspense"
    ]
    for cat in categorias_padrao:
        cursor.execute("INSERT OR IGNORE INTO categorias (nome) VALUES (?)", (cat,))

    conn.commit()
    conn.close()
    print(f"[DB] Banco de dados inicializado em: {DB_PATH}")


def execute_query(query: str, params: tuple = (), fetch: str = None):
    """
    Executa uma query no banco de dados.
    :param query: string SQL
    :param params: parâmetros da query
    :param fetch: 'one', 'all' ou None (para INSERT/UPDATE/DELETE)
    :return: resultado da query ou lastrowid
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        if fetch == "one":
            result = cursor.fetchone()
        elif fetch == "all":
            result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid
        return result
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
