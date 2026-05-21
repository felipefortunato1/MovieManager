-- =============================================================
-- MovieManager - Script de Inicialização do Banco de Dados
-- =============================================================

-- Tabela de Usuários
CREATE TABLE IF NOT EXISTS usuarios (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome  TEXT    NOT NULL,
    login TEXT    UNIQUE NOT NULL,
    senha TEXT    NOT NULL  -- armazenada em SHA-256
);

-- Tabela de Categorias
CREATE TABLE IF NOT EXISTS categorias (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT UNIQUE NOT NULL
);

-- Tabela de Filmes
CREATE TABLE IF NOT EXISTS filmes (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo       TEXT    NOT NULL,
    categoria_id INTEGER NOT NULL REFERENCES categorias(id) ON DELETE SET NULL,
    ano          TEXT,
    genero       TEXT,
    imdb         TEXT,
    descricao    TEXT
);

-- Usuário administrador padrão (senha: admin em SHA-256)
INSERT OR IGNORE INTO usuarios (nome, login, senha)
VALUES ('Administrador', 'admin', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918');

-- Categorias padrão iniciais
INSERT OR IGNORE INTO categorias (nome) VALUES ('Ação');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Aventura');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Comédia');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Drama');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Ficção Científica');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Terror');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Romance');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Animação');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Documentário');
INSERT OR IGNORE INTO categorias (nome) VALUES ('Série');
