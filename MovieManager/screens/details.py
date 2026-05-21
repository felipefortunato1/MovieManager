"""
screens/details.py
Tela de Detalhes do Filme — UI 8
Exibe todas as informações de um filme selecionado.
"""

import tkinter as tk
from screens.base import BaseScreen
from utils.styles import COLORS, FONTS, make_button, make_secondary_button, make_separator
from utils.helpers import format_imdb
from services import movie_service


class DetailsScreen(BaseScreen):
    """Tela de visualização completa dos dados de um filme."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._movie = None
        self._from_screen = "movies"  # tela de origem para voltar
        self._build_ui()

    def _build_ui(self):
        # ─── Barra superior ────────────────────────────────────
        top_bar = tk.Frame(self, bg=COLORS["bg_dark"], pady=12)
        top_bar.pack(fill="x")

        self.btn_back = make_secondary_button(
            top_bar, text="← Voltar",
            command=self._go_back,
            padx=16, pady=6, font=FONTS["small_bold"]
        )
        self.btn_back.pack(side="left", padx=20)

        tk.Label(
            top_bar, text="🎬  Detalhes do Filme",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=10)

        # Botão editar no topo
        self.btn_edit = make_button(
            top_bar, text="✏️ Editar",
            command=self._edit_movie,
            padx=14, pady=6, font=FONTS["small_bold"],
            bg=COLORS["warning"]
        )
        self.btn_edit.pack(side="right", padx=20)

        # ─── Área de conteúdo rolável ──────────────────────────
        canvas = tk.Canvas(self, bg=COLORS["bg_medium"], highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.content = tk.Frame(canvas, bg=COLORS["bg_medium"])
        self._canvas_win = canvas.create_window((0, 0), window=self.content, anchor="nw")

        canvas.bind("<Configure>", lambda e: canvas.itemconfig(self._canvas_win, width=e.width))
        self.content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    def _go_back(self):
        """Volta para a tela de origem."""
        self.navigate_to(self._from_screen)

    def _edit_movie(self):
        """Vai para a tela de filmes."""
        self.navigate_to("movies")

    def _render_movie(self):
        """Renderiza as informações do filme na tela."""
        for widget in self.content.winfo_children():
            widget.destroy()

        if not self._movie:
            tk.Label(
                self.content, text="Filme não encontrado.",
                font=FONTS["body"], fg=COLORS["danger"],
                bg=COLORS["bg_medium"]
            ).pack(pady=40)
            return

        m = self._movie
        outer = tk.Frame(self.content, bg=COLORS["bg_medium"])
        outer.pack(padx=50, pady=30, fill="both")

        # ─── Header: poster fake + info principal ──────────────
        header = tk.Frame(outer, bg=COLORS["bg_dark"],
                          highlightthickness=1, highlightbackground=COLORS["accent"])
        header.pack(fill="x")

        # Poster (placeholder estilizado)
        poster = tk.Frame(header, bg=COLORS["accent"], width=120, height=170)
        poster.pack(side="left", padx=20, pady=20)
        poster.pack_propagate(False)
        tk.Label(
            poster, text="🎬", font=("Segoe UI Emoji", 46),
            bg=COLORS["accent"], fg="#FFFFFF"
        ).place(relx=0.5, rely=0.5, anchor="center")

        # Info principal à direita do poster
        info = tk.Frame(header, bg=COLORS["bg_dark"])
        info.pack(side="left", fill="both", expand=True, pady=20, padx=10)

        tk.Label(
            info, text=m.titulo,
            font=("Segoe UI", 20, "bold"),
            fg=COLORS["text_primary"], bg=COLORS["bg_dark"],
            wraplength=500, justify="left"
        ).pack(anchor="w")

        if m.ano:
            tk.Label(info, text=f"📅 {m.ano}", font=FONTS["body"],
                     fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w", pady=(4, 0))

        if m.categoria_nome:
            tk.Label(info, text=f"🗂️ {m.categoria_nome}", font=FONTS["body"],
                     fg=COLORS["teal"], bg=COLORS["bg_dark"]).pack(anchor="w")

        if m.genero:
            tk.Label(info, text=f"🎭 {m.genero}", font=FONTS["body"],
                     fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")

        if m.imdb:
            tk.Label(
                info, text=format_imdb(m.imdb),
                font=("Segoe UI", 16, "bold"),
                fg=COLORS["warning"], bg=COLORS["bg_dark"]
            ).pack(anchor="w", pady=(8, 0))

        # ─── Separador ─────────────────────────────────────────
        make_separator(outer, COLORS["border"]).pack(fill="x", pady=16)

        # ─── Seção: Sinopse ────────────────────────────────────
        if m.descricao:
            tk.Label(outer, text="📖  Sinopse",
                     font=FONTS["heading"], fg=COLORS["teal"],
                     bg=COLORS["bg_medium"]).pack(anchor="w")

            sinopse_frame = tk.Frame(outer, bg=COLORS["bg_dark"],
                                     padx=20, pady=16)
            sinopse_frame.pack(fill="x", pady=(6, 16))

            tk.Label(
                sinopse_frame, text=m.descricao,
                font=FONTS["body"], fg=COLORS["text_primary"],
                bg=COLORS["bg_dark"],
                wraplength=700, justify="left"
            ).pack(anchor="w")

        # ─── Seção: Ficha Técnica ──────────────────────────────
        tk.Label(outer, text="📋  Ficha Técnica",
                 font=FONTS["heading"], fg=COLORS["teal"],
                 bg=COLORS["bg_medium"]).pack(anchor="w")

        ficha = tk.Frame(outer, bg=COLORS["bg_dark"], padx=20, pady=14)
        ficha.pack(fill="x", pady=(6, 0))

        fields = [
            ("ID no Banco:",    str(m.id)),
            ("Título:",         m.titulo),
            ("Categoria:",      m.categoria_nome or "—"),
            ("Ano:",            m.ano or "—"),
            ("Gênero:",         m.genero or "—"),
            ("Nota IMDB:",      format_imdb(m.imdb) if m.imdb else "—"),
        ]

        for label, value in fields:
            row = tk.Frame(ficha, bg=COLORS["bg_dark"])
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, font=FONTS["body_bold"],
                     fg=COLORS["text_secondary"], bg=COLORS["bg_dark"],
                     width=18, anchor="w").pack(side="left")
            tk.Label(row, text=value, font=FONTS["body"],
                     fg=COLORS["text_primary"], bg=COLORS["bg_dark"]).pack(side="left")

    def on_show(self, movie_id: int = None, from_screen: str = "movies"):
        """
        Chamado pelo controlador ao exibir a tela.
        :param movie_id: ID do filme a exibir
        :param from_screen: tela de origem para o botão Voltar
        """
        if movie_id:
            self._movie = movie_service.get_movie_by_id(movie_id)
        self._from_screen = from_screen
        self._render_movie()
