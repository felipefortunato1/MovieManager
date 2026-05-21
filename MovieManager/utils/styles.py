"""
utils/styles.py
Define a paleta de cores, fontes e estilos para a interface moderna dark-mode.
Aplica estilos globais via ttk.Style para Treeview e outros widgets.
"""

import tkinter as tk
from tkinter import ttk

# ───────────────────────────────────────────────
# PALETA DE CORES (Dark Mode Premium)
# ───────────────────────────────────────────────
COLORS = {
    # Fundos
    "bg_dark":      "#12121A",   # Fundo principal (mais escuro)
    "bg_medium":    "#1E1E2C",   # Fundo de painéis/sidebar
    "bg_light":     "#2A2A3D",   # Fundo de inputs/cards
    "bg_hover":     "#32324A",   # Hover de botões/itens

    # Acentos
    "accent":       "#7C3AED",   # Violeta principal
    "accent_light": "#8B5CF6",   # Violeta mais claro (hover)
    "accent_dark":  "#5B21B6",   # Violeta escuro (pressed)
    "teal":         "#06B6D4",   # Ciano (destaque secundário)
    "teal_light":   "#22D3EE",   # Ciano claro
    "success":      "#10B981",   # Verde (sucesso)
    "danger":       "#EF4444",   # Vermelho (perigo/delete)
    "warning":      "#F59E0B",   # Amarelo (aviso)

    # Texto
    "text_primary":   "#F1F5F9", # Texto principal (quase branco)
    "text_secondary": "#94A3B8", # Texto secundário (cinza claro)
    "text_muted":     "#475569", # Texto desabilitado

    # Bordas
    "border":       "#374151",
    "border_focus": "#7C3AED",

    # Sidebar
    "sidebar_bg":   "#0F0F1A",
    "sidebar_item": "#1A1A2E",
}

# ───────────────────────────────────────────────
# FONTES
# ───────────────────────────────────────────────
FONTS = {
    "title":      ("Segoe UI", 22, "bold"),
    "subtitle":   ("Segoe UI", 14, "bold"),
    "heading":    ("Segoe UI", 12, "bold"),
    "body":       ("Segoe UI", 11),
    "body_bold":  ("Segoe UI", 11, "bold"),
    "small":      ("Segoe UI", 9),
    "small_bold": ("Segoe UI", 9, "bold"),
    "mono":       ("Consolas", 10),
    "logo":       ("Segoe UI", 26, "bold"),
}


def apply_global_styles(root: tk.Tk):
    """Configura os estilos globais do ttk para toda a aplicação."""
    style = ttk.Style(root)
    style.theme_use("clam")

    # ----- Treeview (tabelas de dados) -----
    style.configure(
        "Custom.Treeview",
        background=COLORS["bg_light"],
        foreground=COLORS["text_primary"],
        fieldbackground=COLORS["bg_light"],
        rowheight=32,
        borderwidth=0,
        font=FONTS["body"],
    )
    style.configure(
        "Custom.Treeview.Heading",
        background=COLORS["bg_medium"],
        foreground=COLORS["accent_light"],
        font=FONTS["body_bold"],
        relief="flat",
        borderwidth=0,
    )
    style.map(
        "Custom.Treeview",
        background=[("selected", COLORS["accent"])],
        foreground=[("selected", "#FFFFFF")],
    )
    style.map(
        "Custom.Treeview.Heading",
        background=[("active", COLORS["bg_hover"])],
    )

    # ----- Scrollbar -----
    style.configure(
        "Custom.Vertical.TScrollbar",
        background=COLORS["bg_light"],
        troughcolor=COLORS["bg_dark"],
        bordercolor=COLORS["bg_dark"],
        arrowcolor=COLORS["text_secondary"],
    )

    # ----- Combobox -----
    style.configure(
        "Custom.TCombobox",
        background=COLORS["bg_light"],
        foreground=COLORS["text_primary"],
        fieldbackground=COLORS["bg_light"],
        selectbackground=COLORS["accent"],
        selectforeground="#FFFFFF",
        bordercolor=COLORS["border"],
        darkcolor=COLORS["bg_light"],
        lightcolor=COLORS["bg_light"],
    )
    style.map(
        "Custom.TCombobox",
        fieldbackground=[("readonly", COLORS["bg_light"])],
        foreground=[("readonly", COLORS["text_primary"])],
    )

    # ----- Separator -----
    style.configure(
        "TSeparator",
        background=COLORS["border"],
    )

    # Configura o dropdown do combobox
    root.option_add("*TCombobox*Listbox.background", COLORS["bg_light"])
    root.option_add("*TCombobox*Listbox.foreground", COLORS["text_primary"])
    root.option_add("*TCombobox*Listbox.selectBackground", COLORS["accent"])
    root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
    root.option_add("*TCombobox*Listbox.font", FONTS["body"])


# ───────────────────────────────────────────────
# FACTORY DE WIDGETS ESTILIZADOS
# ───────────────────────────────────────────────

def make_button(parent, text: str, command=None,
                bg: str = None, fg: str = "#FFFFFF",
                width: int = None, padx: int = 20, pady: int = 8,
                font=None, **kwargs) -> tk.Button:
    """Cria um botão estilizado no padrão dark-mode do sistema."""
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg or COLORS["accent"],
        fg=fg,
        activebackground=COLORS["accent_light"],
        activeforeground="#FFFFFF",
        relief="flat",
        bd=0,
        padx=padx,
        pady=pady,
        font=font or FONTS["body_bold"],
        cursor="hand2",
        **kwargs
    )
    if width:
        btn.config(width=width)

    # Hover effect
    def on_enter(e):
        btn.config(bg=COLORS["accent_light"])

    def on_leave(e):
        btn.config(bg=bg or COLORS["accent"])

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


def make_danger_button(parent, text: str, command=None,
                       width: int = None, **kwargs) -> tk.Button:
    """Cria um botão de ação destrutiva (vermelho)."""
    btn = make_button(
        parent, text=text, command=command,
        bg=COLORS["danger"], width=width, **kwargs
    )

    def on_enter(e):
        btn.config(bg="#DC2626")

    def on_leave(e):
        btn.config(bg=COLORS["danger"])

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


def make_secondary_button(parent, text: str, command=None,
                          width: int = None, **kwargs) -> tk.Button:
    """Cria um botão secundário (cinza escuro)."""
    btn = make_button(
        parent, text=text, command=command,
        bg=COLORS["bg_light"], fg=COLORS["text_primary"],
        width=width, **kwargs
    )

    def on_enter(e):
        btn.config(bg=COLORS["bg_hover"])

    def on_leave(e):
        btn.config(bg=COLORS["bg_light"])

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


def make_entry(parent, textvariable=None, show: str = "",
               width: int = 30, font=None, **kwargs) -> tk.Entry:
    """Cria um campo de entrada estilizado."""
    entry = tk.Entry(
        parent,
        textvariable=textvariable,
        show=show,
        width=width,
        bg=COLORS["bg_light"],
        fg=COLORS["text_primary"],
        insertbackground=COLORS["text_primary"],
        selectbackground=COLORS["accent"],
        selectforeground="#FFFFFF",
        relief="flat",
        bd=0,
        font=font or FONTS["body"],
        highlightthickness=1,
        highlightbackground=COLORS["border"],
        highlightcolor=COLORS["border_focus"],
        **kwargs
    )
    return entry


def make_label(parent, text: str = "", font=None,
               fg: str = None, bg: str = None, **kwargs) -> tk.Label:
    """Cria uma label estilizada."""
    return tk.Label(
        parent,
        text=text,
        font=font or FONTS["body"],
        fg=fg or COLORS["text_primary"],
        bg=bg or COLORS["bg_medium"],
        **kwargs
    )


def make_title_label(parent, text: str, bg: str = None) -> tk.Label:
    """Cria uma label de título grande."""
    return tk.Label(
        parent,
        text=text,
        font=FONTS["title"],
        fg=COLORS["text_primary"],
        bg=bg or COLORS["bg_medium"],
    )


def make_frame(parent, bg: str = None, **kwargs) -> tk.Frame:
    """Cria um frame com o fundo padrão do sistema."""
    return tk.Frame(parent, bg=bg or COLORS["bg_medium"], **kwargs)


def make_treeview(parent, columns: list, headings: dict,
                  show_columns: list = None) -> ttk.Treeview:
    """
    Cria um Treeview estilizado.
    :param columns: lista de identificadores de colunas
    :param headings: dict {coluna: texto do cabeçalho}
    :param show_columns: quais colunas exibir (default: todas)
    """
    tree = ttk.Treeview(
        parent,
        columns=columns,
        show="headings",
        style="Custom.Treeview",
    )
    cols_to_show = show_columns or columns
    for col in columns:
        tree.heading(col, text=headings.get(col, col))
        if col not in cols_to_show:
            tree.column(col, width=0, stretch=False)
    return tree


def add_scrollbar(parent, widget) -> ttk.Scrollbar:
    """Adiciona uma scrollbar vertical ao widget dado."""
    scrollbar = ttk.Scrollbar(
        parent,
        orient="vertical",
        command=widget.yview,
        style="Custom.Vertical.TScrollbar",
    )
    widget.configure(yscrollcommand=scrollbar.set)
    return scrollbar


def make_separator(parent, color: str = None) -> tk.Frame:
    """Cria um separador horizontal fino."""
    return tk.Frame(parent, height=1, bg=color or COLORS["border"])
