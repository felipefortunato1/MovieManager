"""
screens/register_user.py
Tela de Cadastro de Usuários — UI 2
CRUD de usuários: Inserir, Listar e Excluir.
"""

import tkinter as tk
from tkinter import ttk
from screens.base import BaseScreen
from utils.styles import (COLORS, FONTS, make_button, make_danger_button,
                           make_secondary_button, make_entry, make_treeview,
                           add_scrollbar, make_separator)
from utils import helpers
from services import auth


class RegisterUserScreen(BaseScreen):
    """Tela para cadastro, listagem e exclusão de usuários."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._build_ui()

    def _build_ui(self):
        """Constrói a interface da tela de usuários."""

        # ─── Barra superior ────────────────────────────────────
        top_bar = tk.Frame(self, bg=COLORS["bg_dark"], pady=12)
        top_bar.pack(fill="x")

        make_secondary_button(
            top_bar, text="← Menu",
            command=lambda: self.navigate_to("menu"),
            padx=16, pady=6, font=FONTS["small_bold"]
        ).pack(side="left", padx=20)

        tk.Label(
            top_bar, text="👥  Gerenciar Usuários",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=10)

        # ─── Layout principal: formulário à esquerda, lista à direita
        main = tk.Frame(self, bg=COLORS["bg_medium"])
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # ─── Formulário (esquerda) ─────────────────────────────
        form_frame = tk.Frame(
            main, bg=COLORS["bg_dark"],
            padx=24, pady=24,
            highlightthickness=1,
            highlightbackground=COLORS["border"]
        )
        form_frame.pack(side="left", fill="y", padx=(0, 20))

        tk.Label(
            form_frame, text="Cadastrar Usuário",
            font=FONTS["heading"], fg=COLORS["accent_light"],
            bg=COLORS["bg_dark"]
        ).pack(anchor="w", pady=(0, 16))

        # Campo: Nome completo
        tk.Label(form_frame, text="Nome Completo *", font=FONTS["small_bold"],
                 fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
        self.var_nome = tk.StringVar()
        make_entry(form_frame, textvariable=self.var_nome, width=28).pack(
            pady=(4, 12), ipady=8, fill="x"
        )

        # Campo: Login
        tk.Label(form_frame, text="Login *", font=FONTS["small_bold"],
                 fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
        self.var_login = tk.StringVar()
        make_entry(form_frame, textvariable=self.var_login, width=28).pack(
            pady=(4, 12), ipady=8, fill="x"
        )

        # Campo: Senha
        tk.Label(form_frame, text="Senha *", font=FONTS["small_bold"],
                 fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
        self.var_senha = tk.StringVar()
        make_entry(form_frame, textvariable=self.var_senha, show="●", width=28).pack(
            pady=(4, 12), ipady=8, fill="x"
        )

        # Campo: Confirmar Senha
        tk.Label(form_frame, text="Confirmar Senha *", font=FONTS["small_bold"],
                 fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
        self.var_confirm = tk.StringVar()
        make_entry(form_frame, textvariable=self.var_confirm, show="●", width=28).pack(
            pady=(4, 16), ipady=8, fill="x"
        )

        make_button(
            form_frame, text="➕  Cadastrar Usuário",
            command=self._create_user, pady=10
        ).pack(fill="x")

        self.lbl_msg = tk.Label(
            form_frame, text="", font=FONTS["small"],
            fg=COLORS["success"], bg=COLORS["bg_dark"],
            wraplength=220
        )
        self.lbl_msg.pack(pady=(8, 0))

        # ─── Lista de usuários (direita) ───────────────────────
        list_frame = tk.Frame(main, bg=COLORS["bg_medium"])
        list_frame.pack(side="left", fill="both", expand=True)

        tk.Label(
            list_frame, text="Usuários Cadastrados",
            font=FONTS["heading"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(anchor="w", pady=(0, 10))

        # Treeview
        tree_frame = tk.Frame(list_frame, bg=COLORS["bg_medium"])
        tree_frame.pack(fill="both", expand=True)

        self.tree = make_treeview(
            tree_frame,
            columns=["id", "nome", "login"],
            headings={"id": "ID", "nome": "Nome Completo", "login": "Login"}
        )
        self.tree.column("id",    width=50,  anchor="center")
        self.tree.column("nome",  width=220, anchor="w")
        self.tree.column("login", width=140, anchor="w")
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = add_scrollbar(tree_frame, self.tree)
        scrollbar.pack(side="right", fill="y")

        # Ações abaixo da lista
        actions = tk.Frame(list_frame, bg=COLORS["bg_medium"])
        actions.pack(fill="x", pady=(8, 0))

        make_danger_button(
            actions, text="🗑  Excluir Selecionado",
            command=self._delete_user
        ).pack(side="left")

        make_secondary_button(
            actions, text="🔄 Atualizar",
            command=self._load_users
        ).pack(side="left", padx=(10, 0))

    def _create_user(self):
        """Cria um novo usuário com validação."""
        nome = self.var_nome.get().strip()
        login_val = self.var_login.get().strip()
        senha = self.var_senha.get()
        confirm = self.var_confirm.get()

        if not helpers.validate_not_empty(nome, login_val, senha,
                                          field_names=["Nome", "Login", "Senha"]):
            return

        if not helpers.validate_login(login_val):
            return

        if not helpers.validate_password(senha, min_length=4):
            return

        if senha != confirm:
            helpers.show_warning("As senhas não coincidem.", "Erro de Validação")
            return

        if auth.login_exists(login_val):
            helpers.show_warning(f"O login '{login_val}' já está em uso.", "Login Duplicado")
            return

        try:
            auth.create_user(nome, login_val, senha)
            self.lbl_msg.config(
                text=f"✅ Usuário '{login_val}' cadastrado com sucesso!",
                fg=COLORS["success"]
            )
            self.var_nome.set("")
            self.var_login.set("")
            self.var_senha.set("")
            self.var_confirm.set("")
            self._load_users()
        except Exception as e:
            self.lbl_msg.config(text=f"❌ Erro: {str(e)}", fg=COLORS["danger"])

    def _delete_user(self):
        """Exclui o usuário selecionado na lista."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione um usuário para excluir.")
            return

        item = self.tree.item(selected[0])
        user_id = int(item["values"][0])
        user_nome = item["values"][1]

        # Impede excluir o próprio usuário logado
        current = self.controller.get_current_user()
        if current and current.id == user_id:
            helpers.show_warning("Você não pode excluir sua própria conta.")
            return

        if not helpers.confirm_delete(user_nome):
            return

        try:
            auth.delete_user(user_id)
            self._load_users()
            self.lbl_msg.config(
                text=f"✅ Usuário '{user_nome}' excluído.",
                fg=COLORS["success"]
            )
        except Exception as e:
            helpers.show_error(f"Erro ao excluir: {str(e)}")

    def _load_users(self):
        """Carrega/recarrega a lista de usuários do banco."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        for user in auth.get_all_users():
            tag = "admin_row" if user.login == "admin" else ""
            self.tree.insert("", "end", values=(user.id, user.nome, user.login), tags=(tag,))

        # Destaca o admin em cor diferente
        self.tree.tag_configure("admin_row", foreground=COLORS["teal"])

    def on_show(self):
        """Recarrega dados ao entrar na tela."""
        self._load_users()
        self.lbl_msg.config(text="")
