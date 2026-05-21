"""
screens/about.py
Tela Sobre — UI 4
Exibe informações do projeto e dos desenvolvedores.
"""

import tkinter as tk
from screens.base import BaseScreen
from utils.styles import COLORS, FONTS, make_button, make_separator


class AboutScreen(BaseScreen):
    """Tela com informações sobre o projeto e desenvolvedores."""

    # ─── ALTERE AQUI OS DADOS DO PROJETO ──────────────────────────
    PROJECT_NAME = "MovieManager"
    PROJECT_THEME = "Sistema de Catálogo e Gerenciamento de Filmes e Séries"
    PROJECT_OBJECTIVE = (
        "Desenvolver uma aplicação desktop completa em Python para gerenciar "
        "um catálogo de filmes e séries, com autenticação de usuários, "
        "operações CRUD completas, integração com a API OMDb para importação "
        "de dados online e exportação de backup em formato JSON compactado em ZIP."
    )
    DEVELOPERS = [
        {"nome": "Felipe Fortunato Freitas",  "matricula": "2840482323008"},
    ]
    COURSE = "Tópicos Especiais em Informática"
    INSTITUTION = "Faculdade de Tecnologia de Ribeirão Preto"
    YEAR = "2026"
    # ──────────────────────────────────────────────────────────────

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._build_ui()

    def _build_ui(self):
        """Constrói a interface da tela Sobre."""

        # ─── Botão voltar ──────────────────────────────────────
        top_bar = tk.Frame(self, bg=COLORS["bg_dark"], pady=12)
        top_bar.pack(fill="x")

        make_button(
            top_bar, text="← Voltar ao Menu",
            command=lambda: self.navigate_to("menu"),
            bg=COLORS["bg_light"], padx=16, pady=6,
            font=FONTS["small_bold"]
        ).pack(side="left", padx=20)

        # ─── Conteúdo centralizado ─────────────────────────────
        canvas = tk.Canvas(self, bg=COLORS["bg_medium"],
                           highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical",
                                 command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = tk.Frame(canvas, bg=COLORS["bg_medium"])
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")

        def on_resize(e):
            canvas.itemconfig(canvas_window, width=e.width)

        def on_frame_config(e):
            canvas.configure(scrollregion=canvas.bbox("all"))

        canvas.bind("<Configure>", on_resize)
        content.bind("<Configure>", on_frame_config)

        # Bind mousewheel
        def on_mousewheel(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)

        inner = tk.Frame(content, bg=COLORS["bg_medium"])
        inner.pack(padx=60, pady=40, fill="both")

        # ─── Ícone e título ────────────────────────────────────
        tk.Label(
            inner, text="🎬", font=("Segoe UI Emoji", 64),
            bg=COLORS["bg_medium"], fg=COLORS["accent"]
        ).pack()

        tk.Label(
            inner, text=self.PROJECT_NAME,
            font=("Segoe UI", 32, "bold"),
            fg=COLORS["accent"], bg=COLORS["bg_medium"]
        ).pack(pady=(0, 4))

        tk.Label(
            inner, text=self.PROJECT_THEME,
            font=FONTS["subtitle"],
            fg=COLORS["text_secondary"], bg=COLORS["bg_medium"]
        ).pack(pady=(0, 30))

        make_separator(inner, COLORS["border"]).pack(fill="x", pady=4)

        # ─── Seção: Objetivo ───────────────────────────────────
        self._section_title(inner, "🎯  Objetivo do Projeto")

        tk.Label(
            inner, text=self.PROJECT_OBJECTIVE,
            font=FONTS["body"], fg=COLORS["text_primary"],
            bg=COLORS["bg_light"],
            wraplength=700, justify="left",
            padx=20, pady=16
        ).pack(fill="x", pady=(4, 20))

        make_separator(inner, COLORS["border"]).pack(fill="x", pady=4)

        # ─── Seção: Desenvolvedores ────────────────────────────
        self._section_title(inner, "👥  Desenvolvedores")

        for dev in self.DEVELOPERS:
            dev_card = tk.Frame(
                inner, bg=COLORS["bg_light"],
                padx=20, pady=14,
                highlightthickness=1,
                highlightbackground=COLORS["accent"]
            )
            dev_card.pack(fill="x", pady=(4, 8))

            tk.Label(
                dev_card, text=f"👤  {dev['nome']}",
                font=FONTS["heading"],
                fg=COLORS["text_primary"], bg=COLORS["bg_light"]
            ).pack(anchor="w")

            tk.Label(
                dev_card,
                text=f"Matrícula:  {dev['matricula']}",
                font=FONTS["body"], fg=COLORS["text_secondary"],
                bg=COLORS["bg_light"]
            ).pack(anchor="w")

        make_separator(inner, COLORS["border"]).pack(fill="x", pady=(20, 4))

        # ─── Seção: Informações Acadêmicas ─────────────────────
        self._section_title(inner, "🎓  Informações Acadêmicas")

        info_card = tk.Frame(inner, bg=COLORS["bg_light"], padx=20, pady=14)
        info_card.pack(fill="x", pady=(4, 20))

        for label, value in [
            ("Disciplina:", self.COURSE),
            ("Instituição:", self.INSTITUTION),
            ("Ano:", self.YEAR),
        ]:
            row = tk.Frame(info_card, bg=COLORS["bg_light"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, font=FONTS["body_bold"],
                     fg=COLORS["text_secondary"], bg=COLORS["bg_light"],
                     width=14, anchor="w").pack(side="left")
            tk.Label(row, text=value, font=FONTS["body"],
                     fg=COLORS["text_primary"], bg=COLORS["bg_light"]).pack(side="left")

        make_separator(inner, COLORS["border"]).pack(fill="x", pady=4)

        # ─── Seção: Tecnologias ────────────────────────────────
        self._section_title(inner, "⚙️  Tecnologias Utilizadas")

        techs = [
            ("🐍", "Python 3",    "Linguagem de programação principal"),
            ("🖼️",  "Tkinter",    "Interface gráfica desktop"),
            ("🗄️",  "SQLite 3",   "Banco de dados relacional"),
            ("🌐", "Requests",   "Consumo de APIs HTTP (OMDb)"),
            ("📄", "JSON",       "Formato de exportação de dados"),
            ("📦", "zipfile",    "Compressão do arquivo de backup"),
        ]

        tech_frame = tk.Frame(inner, bg=COLORS["bg_medium"])
        tech_frame.pack(fill="x", pady=(4, 30))

        for i, (icon, name, desc) in enumerate(techs):
            col = i % 3
            row_idx = i // 3
            if col == 0:
                row_frame = tk.Frame(tech_frame, bg=COLORS["bg_medium"])
                row_frame.pack(fill="x", pady=4)

            tech_card = tk.Frame(
                row_frame, bg=COLORS["bg_dark"],
                padx=16, pady=12
            )
            tech_card.pack(side="left", padx=(0, 8), fill="x", expand=True)

            tk.Label(tech_card, text=icon, font=("Segoe UI Emoji", 22),
                     bg=COLORS["bg_dark"], fg=COLORS["teal"]).pack(side="left", padx=(0, 10))

            info = tk.Frame(tech_card, bg=COLORS["bg_dark"])
            info.pack(side="left", fill="x")

            tk.Label(info, text=name, font=FONTS["body_bold"],
                     fg=COLORS["text_primary"], bg=COLORS["bg_dark"]).pack(anchor="w")
            tk.Label(info, text=desc, font=FONTS["small"],
                     fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")

        # ─── Rodapé ───────────────────────────────────────────
        tk.Label(
            inner,
            text=f"© {self.YEAR} {self.PROJECT_NAME} — Projeto Acadêmico",
            font=FONTS["small"], fg=COLORS["text_muted"],
            bg=COLORS["bg_medium"]
        ).pack(pady=(10, 0))

    def _section_title(self, parent, text: str):
        """Cria um título de seção estilizado."""
        tk.Label(
            parent, text=text,
            font=FONTS["subtitle"],
            fg=COLORS["teal"], bg=COLORS["bg_medium"]
        ).pack(anchor="w", pady=(16, 4))
