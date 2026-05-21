"""
screens/import_api.py
Tela de Importação via API — UI 9
Pesquisa filmes na API OMDb (online) e salva no banco local.
Também suporta importação de dados JSON via URL.
"""

import tkinter as tk
from tkinter import ttk
import threading
from screens.base import BaseScreen
from utils.styles import (COLORS, FONTS, make_button, make_secondary_button,
                           make_entry, make_treeview, add_scrollbar)
from utils import helpers
from services import omdb, movie_service


class ImportAPIScreen(BaseScreen):
    """Tela de importação de filmes via API OMDb e via URL."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._search_results = []  # resultados da última busca OMDb
        self._build_ui()

    def _build_ui(self):
        # ─── Barra superior ────────────────────────────────────
        top_bar = tk.Frame(self, bg=COLORS["bg_dark"], pady=12)
        top_bar.pack(fill="x")

        make_secondary_button(
            top_bar, text="← Menu",
            command=lambda: self.navigate_to("menu"),
            padx=16, pady=6, font=FONTS["small_bold"]
        ).pack(side="left", padx=20)

        tk.Label(
            top_bar, text="🌐  Importar Filmes via API OMDb",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=10)

        # ─── Chave API ─────────────────────────────────────────
        key_bar = tk.Frame(self, bg=COLORS["bg_medium"], pady=10)
        key_bar.pack(fill="x", padx=20)

        tk.Label(
            key_bar, text="🔑 Chave API OMDb:",
            font=FONTS["small_bold"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(side="left", padx=(0, 8))

        self.var_apikey = tk.StringVar(value="569bcd60")
        make_entry(key_bar, textvariable=self.var_apikey, width=20).pack(
            side="left", ipady=6
        )

        tk.Label(
            key_bar, text="  Obtenha em omdbapi.com/apikey.aspx",
            font=FONTS["small"], fg=COLORS["text_muted"],
            bg=COLORS["bg_medium"]
        ).pack(side="left")

        # ─── Separador e abas ──────────────────────────────────
        self._notebook_tabs(self)

    def _notebook_tabs(self, parent):
        """Cria as abas: Pesquisa OMDb e Importar por URL."""

        tab_frame = tk.Frame(parent, bg=COLORS["bg_medium"])
        tab_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Botões de aba
        btn_row = tk.Frame(tab_frame, bg=COLORS["bg_dark"])
        btn_row.pack(fill="x")

        self._tab_content = tk.Frame(tab_frame, bg=COLORS["bg_medium"])
        self._tab_content.pack(fill="both", expand=True)

        self.btn_tab_omdb = tk.Button(
            btn_row, text="🔍  Pesquisar na OMDb",
            font=FONTS["body_bold"],
            bg=COLORS["accent"], fg="#FFFFFF",
            relief="flat", bd=0, padx=20, pady=10,
            cursor="hand2",
            command=lambda: self._switch_tab("omdb")
        )
        self.btn_tab_omdb.pack(side="left")

        self.btn_tab_url = tk.Button(
            btn_row, text="🔗  Importar por URL",
            font=FONTS["body_bold"],
            bg=COLORS["bg_light"], fg=COLORS["text_primary"],
            relief="flat", bd=0, padx=20, pady=10,
            cursor="hand2",
            command=lambda: self._switch_tab("url")
        )
        self.btn_tab_url.pack(side="left", padx=(4, 0))

        self._current_tab = None
        self._build_omdb_tab()
        self._build_url_tab()
        self._switch_tab("omdb")

    def _build_omdb_tab(self):
        """Constrói o conteúdo da aba de pesquisa OMDb."""
        self.omdb_frame = tk.Frame(self._tab_content, bg=COLORS["bg_medium"])

        # Barra de pesquisa
        search_row = tk.Frame(self.omdb_frame, bg=COLORS["bg_dark"], pady=14, padx=14)
        search_row.pack(fill="x")

        tk.Label(
            search_row, text="Título do filme:",
            font=FONTS["body_bold"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 10))

        self.var_omdb_query = tk.StringVar()
        entry = make_entry(search_row, textvariable=self.var_omdb_query, width=35)
        entry.pack(side="left", ipady=8, padx=(0, 10))
        entry.bind("<Return>", lambda e: self._omdb_search())

        make_button(
            search_row, text="🔍 Buscar Online",
            command=self._omdb_search, padx=16, pady=7
        ).pack(side="left")

        # Status
        self.lbl_omdb_status = tk.Label(
            self.omdb_frame, text="",
            font=FONTS["small"], fg=COLORS["text_muted"],
            bg=COLORS["bg_medium"]
        )
        self.lbl_omdb_status.pack(anchor="w", pady=(8, 4))

        # Tabela de resultados
        tree_frame = tk.Frame(self.omdb_frame, bg=COLORS["bg_medium"])
        tree_frame.pack(fill="both", expand=True)

        self.omdb_tree = make_treeview(
            tree_frame,
            columns=["imdbid", "titulo", "ano", "tipo"],
            headings={
                "imdbid": "IMDB ID", "titulo": "Título",
                "ano": "Ano", "tipo": "Tipo"
            }
        )
        self.omdb_tree.column("imdbid", width=100, anchor="center")
        self.omdb_tree.column("titulo", width=280, anchor="w")
        self.omdb_tree.column("ano",    width=70,  anchor="center")
        self.omdb_tree.column("tipo",   width=80,  anchor="center")
        self.omdb_tree.pack(side="left", fill="both", expand=True)

        scrollbar = add_scrollbar(tree_frame, self.omdb_tree)
        scrollbar.pack(side="right", fill="y")

        # Ações
        actions = tk.Frame(self.omdb_frame, bg=COLORS["bg_medium"])
        actions.pack(fill="x", pady=(8, 0))

        make_button(
            actions, text="💾  Importar Selecionado",
            command=self._import_selected, padx=16, pady=8,
            bg=COLORS["success"]
        ).pack(side="left")

        make_button(
            actions, text="📥  Importar Todos os Resultados",
            command=self._import_all, padx=16, pady=8,
            bg=COLORS["teal"]
        ).pack(side="left", padx=(10, 0))

        self.lbl_omdb_msg = tk.Label(
            self.omdb_frame, text="", font=FONTS["small"],
            fg=COLORS["success"], bg=COLORS["bg_medium"]
        )
        self.lbl_omdb_msg.pack(pady=(6, 0))

    def _build_url_tab(self):
        """Constrói o conteúdo da aba de importação por URL."""
        self.url_frame = tk.Frame(self._tab_content, bg=COLORS["bg_medium"])

        info = tk.Frame(self.url_frame, bg=COLORS["bg_dark"], padx=20, pady=16)
        info.pack(fill="x", pady=(10, 0))

        tk.Label(
            info, text="📌  Como funciona:",
            font=FONTS["heading"], fg=COLORS["teal"],
            bg=COLORS["bg_dark"]
        ).pack(anchor="w")

        tk.Label(
            info,
            text=(
                "Informe uma URL que retorne um JSON com dados de filmes.\n"
                "O sistema aceita uma lista JSON ou um objeto com chave 'filmes', 'movies', 'data' ou 'results'.\n"
                "Exemplo: https://raw.githubusercontent.com/LearnWebCode/json-example/master/animals-1.json"
            ),
            font=FONTS["small"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_dark"], wraplength=600, justify="left"
        ).pack(anchor="w", pady=(8, 0))

        # Campo URL
        url_row = tk.Frame(self.url_frame, bg=COLORS["bg_medium"], pady=14)
        url_row.pack(fill="x")

        tk.Label(
            url_row, text="URL do JSON:",
            font=FONTS["body_bold"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(side="left", padx=(0, 10))

        self.var_url = tk.StringVar(
            value="https://raw.githubusercontent.com/prust/wikipedia-movie-data/master/movies.json"
        )
        make_entry(self.url_frame, textvariable=self.var_url, width=65).pack(
            fill="x", ipady=8, pady=(0, 10)
        )

        make_button(
            self.url_frame, text="🔗  Importar da URL",
            command=self._import_from_url, padx=18, pady=9,
            bg=COLORS["teal"]
        ).pack(anchor="w")

        # Área de log
        self.lbl_url_status = tk.Label(
            self.url_frame, text="",
            font=FONTS["small"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"], wraplength=700, justify="left"
        )
        self.lbl_url_status.pack(anchor="w", pady=(12, 0))

        # Tabela de dados importados da URL
        tk.Label(
            self.url_frame, text="Dados importados:",
            font=FONTS["heading"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(anchor="w", pady=(16, 6))

        tree_frame2 = tk.Frame(self.url_frame, bg=COLORS["bg_medium"])
        tree_frame2.pack(fill="both", expand=True)

        self.url_tree = make_treeview(
            tree_frame2,
            columns=["titulo", "ano", "genero"],
            headings={"titulo": "Título", "ano": "Ano", "genero": "Gênero"}
        )
        self.url_tree.column("titulo", width=300, anchor="w")
        self.url_tree.column("ano",    width=70,  anchor="center")
        self.url_tree.column("genero", width=200, anchor="w")
        self.url_tree.pack(side="left", fill="both", expand=True)

        add_scrollbar(tree_frame2, self.url_tree).pack(side="right", fill="y")

    def _switch_tab(self, tab: str):
        """Troca entre as abas OMDb e URL."""
        self.omdb_frame.pack_forget()
        self.url_frame.pack_forget()

        if tab == "omdb":
            self.omdb_frame.pack(fill="both", expand=True, pady=10)
            self.btn_tab_omdb.config(bg=COLORS["accent"])
            self.btn_tab_url.config(bg=COLORS["bg_light"])
        else:
            self.url_frame.pack(fill="both", expand=True, pady=10)
            self.btn_tab_url.config(bg=COLORS["accent"])
            self.btn_tab_omdb.config(bg=COLORS["bg_light"])
        self._current_tab = tab

    def _omdb_search(self):
        """Pesquisa filmes na OMDb em thread separada (não trava a UI)."""
        query = self.var_omdb_query.get().strip()
        api_key = self.var_apikey.get().strip()

        if not query:
            helpers.show_warning("Digite o título do filme para pesquisar.")
            return
        if not api_key:
            helpers.show_warning("Informe a chave da API OMDb.")
            return

        self.lbl_omdb_status.config(text="⏳ Pesquisando...", fg=COLORS["warning"])
        self.update()

        def task():
            try:
                results = omdb.search_movies_list(query, api_key)
                self._search_results = results
                self.after(0, lambda: self._populate_omdb_results(results))
            except Exception as e:
                self.after(0, lambda: self.lbl_omdb_status.config(
                    text=f"❌ Erro: {str(e)}", fg=COLORS["danger"]
                ))

        threading.Thread(target=task, daemon=True).start()

    def _populate_omdb_results(self, results: list):
        """Preenche a tabela com resultados da OMDb."""
        for item in self.omdb_tree.get_children():
            self.omdb_tree.delete(item)
        for r in results:
            self.omdb_tree.insert("", "end", values=(
                r.get("imdbID", ""), r.get("Title", ""),
                r.get("Year", ""), r.get("Type", "movie")
            ))
        self.lbl_omdb_status.config(
            text=f"✅ {len(results)} resultado(s) encontrado(s).",
            fg=COLORS["success"] if results else COLORS["text_muted"]
        )

    def _import_selected(self):
        """Importa o filme selecionado da OMDb com detalhes completos."""
        selected = self.omdb_tree.selection()
        if not selected:
            helpers.show_warning("Selecione um filme para importar.")
            return

        imdb_id = self.omdb_tree.item(selected[0])["values"][0]
        api_key = self.var_apikey.get().strip()

        if not api_key:
            helpers.show_warning("Informe a chave da API OMDb.")
            return

        self.lbl_omdb_msg.config(text="⏳ Buscando detalhes...", fg=COLORS["warning"])
        self.update()

        def task():
            try:
                details = omdb.get_movie_details(imdb_id, api_key)
                if details:
                    omdb.import_movie_from_omdb(details)
                    self.after(0, lambda: self.lbl_omdb_msg.config(
                        text=f"✅ '{details.get('Title', '')}' importado com sucesso!",
                        fg=COLORS["success"]
                    ))
                else:
                    self.after(0, lambda: self.lbl_omdb_msg.config(
                        text="❌ Não foi possível obter os detalhes.",
                        fg=COLORS["danger"]
                    ))
            except Exception as e:
                self.after(0, lambda: self.lbl_omdb_msg.config(
                    text=f"❌ Erro: {str(e)}", fg=COLORS["danger"]
                ))

        threading.Thread(target=task, daemon=True).start()

    def _import_all(self):
        """Importa todos os resultados listados na tabela."""
        if not self._search_results:
            helpers.show_warning("Pesquise filmes antes de importar todos.")
            return

        api_key = self.var_apikey.get().strip()
        if not api_key:
            helpers.show_warning("Informe a chave da API OMDb.")
            return

        self.lbl_omdb_msg.config(text="⏳ Importando...", fg=COLORS["warning"])
        self.update()

        def task():
            count = 0
            for r in self._search_results:
                try:
                    imdb_id = r.get("imdbID")
                    if imdb_id:
                        details = omdb.get_movie_details(imdb_id, api_key)
                        if details:
                            omdb.import_movie_from_omdb(details)
                            count += 1
                except Exception:
                    continue

            self.after(0, lambda: self.lbl_omdb_msg.config(
                text=f"✅ {count} filme(s) importado(s) com sucesso!",
                fg=COLORS["success"]
            ))

        threading.Thread(target=task, daemon=True).start()

    def _import_from_url(self):
        """Importa dados de filmes de uma URL JSON."""
        url = self.var_url.get().strip()
        if not url:
            helpers.show_warning("Informe a URL do JSON.")
            return

        self.lbl_url_status.config(text="⏳ Conectando...", fg=COLORS["warning"])
        self.update()

        def task():
            try:
                data = omdb.import_from_url(url)

                # Limpa tabela
                self.after(0, lambda: [self.url_tree.delete(i)
                                       for i in self.url_tree.get_children()])

                count = 0
                for item in data[:50]:   # Limita 50 itens para não sobrecarregar
                    titulo  = item.get("title") or item.get("titulo") or item.get("Title") or ""
                    ano     = str(item.get("year") or item.get("ano") or item.get("Year") or "")
                    genero  = item.get("genre") or item.get("genero") or item.get("Genre") or "Outros"

                    if not titulo:
                        continue

                    # Insere na tabela
                    self.after(0, lambda t=titulo, a=ano, g=genero:
                               self.url_tree.insert("", "end", values=(t, a, g)))

                    # Salva no banco
                    try:
                        from services.category_service import get_or_create_category
                        from services.movie_service import create_movie
                        cat_id = get_or_create_category(genero.split(",")[0].strip())
                        create_movie(titulo=titulo, categoria_id=cat_id,
                                     ano=ano, genero=genero)
                        count += 1
                    except Exception:
                        pass

                self.after(0, lambda: self.lbl_url_status.config(
                    text=f"✅ {count} de {len(data)} registro(s) importado(s) com sucesso!",
                    fg=COLORS["success"]
                ))

            except Exception as e:
                self.after(0, lambda: self.lbl_url_status.config(
                    text=f"❌ Erro: {str(e)}", fg=COLORS["danger"]
                ))

        threading.Thread(target=task, daemon=True).start()

    def on_show(self):
        """Recarrega ao entrar na tela."""
        self.lbl_omdb_msg.config(text="")
        self.lbl_omdb_status.config(text="")
