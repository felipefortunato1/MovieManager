"""
screens/search.py
Tela de Pesquisa de Filmes — UI 7
Pesquisa filmes por título no banco local e exibe resultados em tabela.
"""

import tkinter as tk
from screens.base import BaseScreen
from utils.styles import (COLORS, FONTS, make_button, make_secondary_button,
                           make_entry, make_treeview, add_scrollbar)
from utils import helpers
from services import movie_service


class SearchScreen(BaseScreen):
    """Tela de pesquisa de filmes por título."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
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
            top_bar, text="🔍  Pesquisar Filmes",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=10)

        # ─── Barra de pesquisa ─────────────────────────────────
        search_frame = tk.Frame(self, bg=COLORS["bg_dark"], pady=18)
        search_frame.pack(fill="x", padx=20)

        tk.Label(
            search_frame, text="Pesquisar por título:",
            font=FONTS["body_bold"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 12))

        self.var_query = tk.StringVar()
        entry = make_entry(search_frame, textvariable=self.var_query, width=40)
        entry.pack(side="left", ipady=8, padx=(0, 10))
        entry.bind("<Return>", lambda e: self._do_search())

        make_button(
            search_frame, text="🔍 Pesquisar",
            command=self._do_search, padx=20, pady=7
        ).pack(side="left")

        make_secondary_button(
            search_frame, text="🔄 Todos",
            command=self._load_all, padx=12, pady=7
        ).pack(side="left", padx=(10, 0))

        # ─── Resultado ─────────────────────────────────────────
        result_frame = tk.Frame(self, bg=COLORS["bg_medium"])
        result_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        self.lbl_result = tk.Label(
            result_frame, text="Digite algo para pesquisar ou clique em 'Todos'.",
            font=FONTS["body"], fg=COLORS["text_muted"],
            bg=COLORS["bg_medium"]
        )
        self.lbl_result.pack(anchor="w", pady=(0, 8))

        tree_frame = tk.Frame(result_frame, bg=COLORS["bg_medium"])
        tree_frame.pack(fill="both", expand=True)

        self.tree = make_treeview(
            tree_frame,
            columns=["id", "titulo", "categoria", "ano", "genero", "imdb"],
            headings={
                "id": "ID", "titulo": "Título", "categoria": "Categoria",
                "ano": "Ano", "genero": "Gênero", "imdb": "IMDB"
            }
        )
        self.tree.column("id",        width=45,  anchor="center")
        self.tree.column("titulo",    width=220, anchor="w")
        self.tree.column("categoria", width=110, anchor="w")
        self.tree.column("ano",       width=55,  anchor="center")
        self.tree.column("genero",    width=130, anchor="w")
        self.tree.column("imdb",      width=70,  anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._view_details())

        scrollbar = add_scrollbar(tree_frame, self.tree)
        scrollbar.pack(side="right", fill="y")

        # Ações
        actions = tk.Frame(result_frame, bg=COLORS["bg_medium"])
        actions.pack(fill="x", pady=(8, 0))

        make_button(
            actions, text="👁 Ver Detalhes",
            command=self._view_details, pady=7
        ).pack(side="left")

        make_button(
            actions, text="✏️ Editar",
            command=self._go_edit, pady=7,
            bg=COLORS["warning"]
        ).pack(side="left", padx=(10, 0))

    def _do_search(self):
        """Pesquisa filmes pelo título."""
        query = self.var_query.get().strip()
        if not query:
            helpers.show_warning("Digite um termo de pesquisa.", "Pesquisa")
            return
        movies = movie_service.search_movies(query)
        self._populate(movies, f"'{query}': {len(movies)} resultado(s)")

    def _load_all(self):
        """Carrega todos os filmes."""
        movies = movie_service.get_all_movies()
        self._populate(movies, f"Todos os filmes: {len(movies)} cadastrado(s)")

    def _populate(self, movies: list, label: str):
        """Preenche a tabela com os filmes fornecidos."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        for m in movies:
            imdb_str = m.imdb if m.imdb and m.imdb != "N/A" else "—"
            self.tree.insert("", "end", values=(
                m.id, m.titulo, m.categoria_nome or "—",
                m.ano or "—", m.genero or "—", imdb_str
            ))
        self.lbl_result.config(
            text=label,
            fg=COLORS["teal"] if movies else COLORS["text_muted"]
        )

    def _view_details(self):
        """Navega para a tela de detalhes do filme selecionado."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione um filme para ver os detalhes.")
            return
        movie_id = int(self.tree.item(selected[0])["values"][0])
        self.controller.show_screen("details", movie_id=movie_id)

    def _go_edit(self):
        """Navega para a tela de filmes com o filme selecionado em edição."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione um filme para editar.")
            return
        self.navigate_to("movies")

    def on_show(self):
        """Recarrega ao entrar na tela."""
        self.var_query.set("")
        self._load_all()
