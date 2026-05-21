"""
screens/menu.py
Tela Principal/Menu — UI 3
Dashboard com sidebar de navegação lateral e painel de estatísticas.
"""

import tkinter as tk
from screens.base import BaseScreen
from utils.styles import COLORS, FONTS, make_frame, make_separator
from services.auth import count_users
from services.category_service import count_categories
from services.movie_service import count_movies


class MenuScreen(BaseScreen):
    """Tela principal com sidebar de navegação e dashboard de estatísticas."""

    # Itens do menu lateral: (ícone, texto, nome_da_tela)
    MENU_ITEMS = [
        ("🏠", "Dashboard",          "menu"),
        ("🎬", "Filmes",             "movies"),
        ("🔍", "Pesquisar",          "search"),
        ("🗂️",  "Categorias",        "categories"),
        ("🌐", "Importar (API)",     "import_api"),
        ("💾", "Exportar Backup",    "export"),
        ("👥", "Usuários",           "register_user"),
        ("ℹ️",  "Sobre",             "about"),
    ]

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._active_item = "menu"
        self._sidebar_btns = {}
        self._build_ui()

    def _build_ui(self):
        """Constrói o layout principal: sidebar + área de conteúdo."""

        # ─── Sidebar esquerda ──────────────────────────────────
        self.sidebar = tk.Frame(self, bg=COLORS["sidebar_bg"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo na sidebar
        logo_frame = tk.Frame(self.sidebar, bg=COLORS["sidebar_bg"], pady=20)
        logo_frame.pack(fill="x")
        tk.Label(
            logo_frame, text="🎬 MovieManager",
            font=("Segoe UI", 13, "bold"),
            fg=COLORS["accent_light"], bg=COLORS["sidebar_bg"]
        ).pack(padx=20)
        make_separator(self.sidebar, COLORS["border"]).pack(fill="x", padx=10)

        # Itens do menu
        self.items_frame = tk.Frame(self.sidebar, bg=COLORS["sidebar_bg"])
        self.items_frame.pack(fill="both", expand=True, pady=10)

        for icon, label, screen in self.MENU_ITEMS:
            self._create_menu_item(icon, label, screen)

        make_separator(self.sidebar, COLORS["border"]).pack(fill="x", padx=10, pady=4)

        # Botão logout na sidebar
        logout_btn = tk.Button(
            self.sidebar,
            text="🚪  Sair",
            font=FONTS["body"],
            fg=COLORS["danger"],
            bg=COLORS["sidebar_bg"],
            activebackground=COLORS["bg_medium"],
            activeforeground=COLORS["danger"],
            relief="flat", bd=0,
            padx=20, pady=10,
            cursor="hand2",
            anchor="w",
            command=self.controller.logout
        )
        logout_btn.pack(fill="x", pady=(0, 10))
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#1A0A0A"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg=COLORS["sidebar_bg"]))

        # Usuário logado no fundo da sidebar
        self.lbl_user = tk.Label(
            self.sidebar, text="", font=FONTS["small"],
            fg=COLORS["text_muted"], bg=COLORS["sidebar_bg"]
        )
        self.lbl_user.pack(side="bottom", pady=10)

        # ─── Área de conteúdo direita ──────────────────────────
        self.content = tk.Frame(self, bg=COLORS["bg_medium"])
        self.content.pack(side="left", fill="both", expand=True)

        self._build_dashboard()

    def _create_menu_item(self, icon: str, label: str, screen: str):
        """Cria um botão de item no menu lateral."""
        btn = tk.Button(
            self.items_frame,
            text=f"  {icon}  {label}",
            font=FONTS["body"],
            fg=COLORS["text_primary"],
            bg=COLORS["sidebar_bg"],
            activebackground=COLORS["accent"],
            activeforeground="#FFFFFF",
            relief="flat", bd=0,
            padx=16, pady=10,
            cursor="hand2",
            anchor="w",
            command=lambda s=screen: self._navigate(s)
        )
        btn.pack(fill="x", padx=8, pady=2)

        def on_enter(e, b=btn, s=screen):
            if s != self._active_item:
                b.config(bg=COLORS["bg_hover"])

        def on_leave(e, b=btn, s=screen):
            if s != self._active_item:
                b.config(bg=COLORS["sidebar_bg"])

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        self._sidebar_btns[screen] = btn

    def _navigate(self, screen_name: str):
        """Navega para a tela selecionada pelo menu."""
        if screen_name == "menu":
            # Reexibe o dashboard dentro do conteúdo
            for widget in self.content.winfo_children():
                widget.destroy()
            self._build_dashboard()
            self._set_active(screen_name)
        else:
            self._set_active(screen_name)
            self.navigate_to(screen_name)

    def _set_active(self, screen_name: str):
        """Marca o item do menu como ativo (highlight)."""
        for name, btn in self._sidebar_btns.items():
            if name == screen_name:
                btn.config(bg=COLORS["accent"], fg="#FFFFFF")
            else:
                btn.config(bg=COLORS["sidebar_bg"], fg=COLORS["text_primary"])
        self._active_item = screen_name

    def _build_dashboard(self):
        """Constrói o painel de estatísticas do dashboard."""
        for widget in self.content.winfo_children():
            widget.destroy()

        # Cabeçalho
        header = tk.Frame(self.content, bg=COLORS["bg_dark"], pady=25)
        header.pack(fill="x")

        user = self.controller.get_current_user()
        nome_usuario = user.nome if user else "Usuário"

        tk.Label(
            header, text=f"Bem-vindo, {nome_usuario}! 👋",
            font=FONTS["title"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(padx=30, anchor="w")
        tk.Label(
            header, text="Gerencie seu catálogo de filmes e séries.",
            font=FONTS["body"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_dark"]
        ).pack(padx=30, anchor="w")

        # Cards de estatísticas
        stats_frame = tk.Frame(self.content, bg=COLORS["bg_medium"])
        stats_frame.pack(fill="x", padx=30, pady=25)

        tk.Label(
            stats_frame, text="Estatísticas do Sistema",
            font=FONTS["heading"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(anchor="w", pady=(0, 12))

        cards_row = tk.Frame(stats_frame, bg=COLORS["bg_medium"])
        cards_row.pack(fill="x")

        self._stat_card(cards_row, "🎬", str(count_movies()),  "Filmes",     COLORS["accent"])
        self._stat_card(cards_row, "🗂️",  str(count_categories()), "Categorias", COLORS["teal"])
        self._stat_card(cards_row, "👥", str(count_users()),   "Usuários",   COLORS["success"])

        # Atalhos rápidos
        quick_frame = tk.Frame(self.content, bg=COLORS["bg_medium"])
        quick_frame.pack(fill="x", padx=30, pady=(0, 20))

        tk.Label(
            quick_frame, text="Ações Rápidas",
            font=FONTS["heading"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(anchor="w", pady=(0, 12))

        row = tk.Frame(quick_frame, bg=COLORS["bg_medium"])
        row.pack(fill="x")

        self._quick_action(row, "➕ Novo Filme",        "movies",     COLORS["accent"])
        self._quick_action(row, "🔍 Pesquisar",         "search",     COLORS["teal"])
        self._quick_action(row, "🌐 Importar da API",   "import_api", COLORS["warning"])
        self._quick_action(row, "💾 Exportar Backup",   "export",     COLORS["success"])

    def _stat_card(self, parent, icon: str, value: str, label: str, color: str):
        """Cria um card de estatística."""
        card = tk.Frame(
            parent, bg=COLORS["bg_dark"],
            padx=24, pady=20,
            highlightthickness=1,
            highlightbackground=color
        )
        card.pack(side="left", padx=(0, 16))

        tk.Label(card, text=icon, font=("Segoe UI Emoji", 28),
                 bg=COLORS["bg_dark"], fg=color).pack()
        tk.Label(card, text=value, font=("Segoe UI", 28, "bold"),
                 bg=COLORS["bg_dark"], fg=color).pack()
        tk.Label(card, text=label, font=FONTS["small"],
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"]).pack()

    def _quick_action(self, parent, text: str, screen: str, color: str):
        """Cria um botão de ação rápida."""
        btn = tk.Button(
            parent, text=text, font=FONTS["body_bold"],
            fg="#FFFFFF", bg=color, relief="flat", bd=0,
            padx=18, pady=10, cursor="hand2",
            command=lambda s=screen: self._navigate(s)
        )
        btn.pack(side="left", padx=(0, 10))

    def on_show(self):
        """Recarrega os dados quando o menu é exibido."""
        user = self.controller.get_current_user()
        if user:
            self.lbl_user.config(text=f"👤 {user.login}")
        self._set_active("menu")
        for widget in self.content.winfo_children():
            widget.destroy()
        self._build_dashboard()
