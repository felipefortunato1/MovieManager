# 🎬 MovieManager

Sistema desktop para gerenciamento de catálogo de filmes e séries, desenvolvido em Python com Tkinter e SQLite.

## 📋 Pré-requisitos

- Python 3.8 ou superior
- pip

## 🚀 Instalação e Execução

```bash
# 1. Clone ou extraia o projeto
cd MovieManager

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute o sistema
python main.py
```

## 🔑 Acesso Inicial

- **Usuário**: `admin`
- **Senha**: `admin`

> ⚠️ Recomendamos alterar a senha após o primeiro acesso.

## 🎯 Funcionalidades

- ✅ Autenticação de usuários com senha criptografada
- ✅ CRUD completo de Filmes, Categorias e Usuários
- ✅ Pesquisa de filmes por título
- ✅ Visualização detalhada de cada filme
- ✅ Importação de filmes via API OMDb (internet)
- ✅ Exportação de dados em JSON compactado em ZIP

## 🔑 API OMDb (para importação online)

## 🗄️ Banco de Dados

O banco de dados (`movies.db`) é criado automaticamente na primeira execução.

### Tabelas:
| Tabela | Descrição |
|--------|-----------|
| `usuarios` | Usuários com acesso ao sistema |
| `categorias` | Categorias de filmes |
| `filmes` | Catálogo de filmes e séries |

## 📁 Estrutura do Projeto

```
MovieManager/
├── main.py               # Ponto de entrada da aplicação
├── init_db.sql           # Script SQL de inicialização
├── requirements.txt      # Dependências Python
├── database/             # Conexão e configuração do SQLite
├── models/               # Modelos de dados
├── screens/              # Todas as telas da aplicação (10 UIs)
├── services/             # Lógica de negócio
└── utils/                # Estilos e utilitários
```