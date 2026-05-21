"""
services/backup.py
Serviço de exportação e importação de dados em formato JSON + ZIP.
"""

import json
import zipfile
import os
from datetime import datetime
from database.connection import execute_query
from services.category_service import get_or_create_category
from services.movie_service import create_movie
from services.auth import create_user, login_exists


def export_to_json_zip(output_path: str) -> str:
    """
    Exporta todos os dados do banco (usuários, categorias, filmes) para
    um arquivo JSON, compactado em ZIP.
    :param output_path: caminho completo do arquivo ZIP a ser salvo
    :return: caminho do arquivo gerado
    """
    # ----- Coleta dados de todas as tabelas -----
    usuarios = execute_query("SELECT * FROM usuarios ORDER BY nome", fetch="all")
    categorias = execute_query("SELECT * FROM categorias ORDER BY nome", fetch="all")
    filmes = execute_query("""
        SELECT f.*, c.nome AS categoria_nome
        FROM filmes f
        LEFT JOIN categorias c ON f.categoria_id = c.id
        ORDER BY f.titulo
    """, fetch="all")

    # ----- Converte para listas de dicionários -----
    data = {
        "exportado_em": datetime.now().isoformat(),
        "sistema": "MovieManager v1.0",
        "usuarios": [dict(r) for r in usuarios],
        "categorias": [dict(r) for r in categorias],
        "filmes": [dict(r) for r in filmes],
        "totais": {
            "usuarios": len(usuarios),
            "categorias": len(categorias),
            "filmes": len(filmes),
        }
    }

    # ----- Gera o JSON em string -----
    json_content = json.dumps(data, ensure_ascii=False, indent=2)

    # ----- Compacta em ZIP -----
    json_filename = "backup_moviemanager.json"
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(json_filename, json_content.encode("utf-8"))

    return output_path


def import_from_json_zip(zip_path: str) -> dict:
    """
    Importa dados de um arquivo ZIP contendo JSON exportado pelo sistema.
    :param zip_path: caminho do arquivo ZIP
    :return: dicionário com contagem de itens importados
    """
    counts = {"usuarios": 0, "categorias": 0, "filmes": 0, "erros": 0}

    with zipfile.ZipFile(zip_path, "r") as zf:
        # Encontra o arquivo JSON dentro do ZIP
        json_files = [n for n in zf.namelist() if n.endswith(".json")]
        if not json_files:
            raise ValueError("Nenhum arquivo JSON encontrado no ZIP.")

        with zf.open(json_files[0]) as jf:
            data = json.loads(jf.read().decode("utf-8"))

    # ----- Importa categorias -----
    for cat in data.get("categorias", []):
        try:
            get_or_create_category(cat.get("nome", "").strip())
            counts["categorias"] += 1
        except Exception:
            counts["erros"] += 1

    # ----- Importa filmes -----
    for filme in data.get("filmes", []):
        try:
            titulo = filme.get("titulo", "").strip()
            if not titulo:
                continue
            cat_nome = filme.get("categoria_nome") or "Outros"
            cat_id = get_or_create_category(cat_nome)
            create_movie(
                titulo=titulo,
                categoria_id=cat_id,
                ano=filme.get("ano", ""),
                genero=filme.get("genero", ""),
                imdb=filme.get("imdb", ""),
                descricao=filme.get("descricao", "")
            )
            counts["filmes"] += 1
        except Exception:
            counts["erros"] += 1

    return counts


def get_export_preview() -> dict:
    """
    Retorna uma prévia dos dados que serão exportados (contagens).
    """
    usuarios = execute_query("SELECT COUNT(*) as total FROM usuarios", fetch="one")
    categorias = execute_query("SELECT COUNT(*) as total FROM categorias", fetch="one")
    filmes = execute_query("SELECT COUNT(*) as total FROM filmes", fetch="one")

    return {
        "usuarios": usuarios["total"] if usuarios else 0,
        "categorias": categorias["total"] if categorias else 0,
        "filmes": filmes["total"] if filmes else 0,
    }
