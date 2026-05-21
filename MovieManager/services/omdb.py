"""
services/omdb.py
Serviço de integração com a API OMDb (Open Movie Database).
Utiliza o módulo Requests para buscar dados de filmes online.
"""

import requests
from typing import Optional, List, Dict
from services.category_service import get_or_create_category
from services.movie_service import create_movie

# URL base da API OMDb
OMDB_BASE_URL = "http://www.omdbapi.com/"

# Timeout para requisições (segundos)
REQUEST_TIMEOUT = 10


def search_movie_online(title: str, api_key: str, year: str = "") -> Optional[Dict]:
    """
    Busca um filme na API OMDb pelo título.
    :param title: título do filme a buscar
    :param api_key: chave de API OMDb
    :param year: ano opcional para filtrar
    :return: dicionário com dados do filme ou None se não encontrado
    """
    params = {
        "t": title,
        "apikey": api_key,
        "type": "movie",
    }
    if year:
        params["y"] = year

    try:
        response = requests.get(OMDB_BASE_URL, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        if data.get("Response") == "True":
            return data
        return None

    except requests.exceptions.ConnectionError:
        raise ConnectionError("Sem conexão com a internet. Verifique sua rede.")
    except requests.exceptions.Timeout:
        raise TimeoutError("A requisição demorou muito. Tente novamente.")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erro na requisição: {str(e)}")


def search_movies_list(query: str, api_key: str) -> List[Dict]:
    """
    Busca uma lista de filmes na API OMDb por um termo de pesquisa.
    :return: lista de dicionários com resultados parciais
    """
    params = {
        "s": query,
        "apikey": api_key,
        "type": "movie",
    }

    try:
        response = requests.get(OMDB_BASE_URL, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        if data.get("Response") == "True":
            return data.get("Search", [])
        return []

    except requests.exceptions.ConnectionError:
        raise ConnectionError("Sem conexão com a internet. Verifique sua rede.")
    except requests.exceptions.Timeout:
        raise TimeoutError("A requisição demorou muito. Tente novamente.")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erro na requisição: {str(e)}")


def get_movie_details(imdb_id: str, api_key: str) -> Optional[Dict]:
    """
    Busca detalhes completos de um filme pelo seu ID IMDB.
    :param imdb_id: ID IMDB no formato 'tt1234567'
    :param api_key: chave de API OMDb
    :return: dicionário completo do filme
    """
    params = {
        "i": imdb_id,
        "apikey": api_key,
        "plot": "full",
    }

    try:
        response = requests.get(OMDB_BASE_URL, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        return data if data.get("Response") == "True" else None

    except requests.exceptions.ConnectionError:
        raise ConnectionError("Sem conexão com a internet.")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erro na requisição: {str(e)}")


def import_movie_from_omdb(movie_data: Dict) -> int:
    """
    Salva os dados de um filme retornado pela OMDb no banco local.
    :param movie_data: dicionário com dados do filme (formato OMDb)
    :return: ID do filme salvo no banco
    """
    titulo = movie_data.get("Title", "Sem título")
    ano = movie_data.get("Year", "")
    genero = movie_data.get("Genre", "")
    imdb_rating = movie_data.get("imdbRating", "N/A")
    descricao = movie_data.get("Plot", "")

    # Pega o primeiro gênero para criar/buscar a categoria
    primeiro_genero = genero.split(",")[0].strip() if genero else "Outros"
    categoria_id = get_or_create_category(primeiro_genero)

    # Cria o filme no banco de dados
    return create_movie(
        titulo=titulo,
        categoria_id=categoria_id,
        ano=ano,
        genero=genero,
        imdb=imdb_rating,
        descricao=descricao
    )


def import_from_url(url: str) -> List[Dict]:
    """
    Importa uma lista de filmes de um endereço web (JSON).
    Requisito acadêmico: importar dados de uma URL via Requests.
    :param url: endereço web contendo JSON com dados de filmes
    :return: lista de dicionários com os dados importados
    """
    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        data = response.json()

        # Suporta JSON que seja lista direta ou com chave 'filmes'
        if isinstance(data, list):
            return data
        elif isinstance(data, dict):
            for key in ("filmes", "movies", "data", "results"):
                if key in data and isinstance(data[key], list):
                    return data[key]
        return []

    except requests.exceptions.ConnectionError:
        raise ConnectionError("Sem conexão com a internet. Verifique sua rede.")
    except requests.exceptions.Timeout:
        raise TimeoutError("URL demorou muito para responder.")
    except ValueError:
        raise ValueError("O conteúdo da URL não é um JSON válido.")
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Erro ao acessar URL: {str(e)}")
