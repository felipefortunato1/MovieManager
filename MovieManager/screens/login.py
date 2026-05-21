"""
screens/login.py
Tela de Login — UI 1
Permite autenticação do usuário com login e senha.
"""

import tkinter as tk
from screens.base import BaseScreen
from utils.styles import (COLORS, FONTS, make_button, make_entry,
                           make_label, make_frame)
from utils import helpers
from services import auth


class LoginScreen(BaseScreen):
    """Tela de login com validação de usuário e senha."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_dark"])
        self._build_ui()

    def _build_ui(self):
        """Constrói todos os elementos da interface de login."""

        # ─── Container centralizado ───────────────────────────────
        container = tk.Frame(self, bg=COLORS["bg_dark"])
        container.place(relx=0.5, rely=0.5, anchor="center")

        # ─── Logo / Ícone ─────────────────────────────────────────
        logo_frame = tk.Frame(container, bg=COLORS["bg_dark"])
        logo_frame.pack(pady=(0, 10))

        tk.Label(
            logo_frame, text="🎬", font=("Segoe UI Emoji", 56),
            bg=COLORS["bg_dark"], fg=COLORS["accent"]
        ).pack()

        # ─── Título ───────────────────────────────────────────────
        tk.Label(
            container, text="MovieManager",
            font=FONTS["logo"], fg=COLORS["accent"],
            bg=COLORS["bg_dark"]
        ).pack()

        tk.Label(
            container, text="Sistema de Catálogo de Filmes",
            font=FONTS["small"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_dark"]
        ).pack(pady=(0, 30))

        # ─── Card do formulário de login ──────────────────────────
        card = tk.Frame(
            container, bg=COLORS["bg_medium"],
            padx=40, pady=35,
            highlightthickness=1,
            highlightbackground=COLORS["border"]
        )
        card.pack(ipadx=10, ipady=10)

        tk.Label(
            card, text="Entrar no Sistema",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_medium"]
        ).pack(pady=(0, 20))

        # ─── Campo: Login ─────────────────────────────────────────
        tk.Label(
            card, text="Usuário", font=FONTS["small_bold"],
            fg=COLORS["text_secondary"], bg=COLORS["bg_medium"], anchor="w"
        ).pack(fill="x")

        self.var_login = tk.StringVar()
        entry_login = make_entry(card, textvariable=self.var_login, width=32)
        entry_login.pack(pady=(4, 16), ipady=8, fill="x")
        entry_login.bind("<Return>", lambda e: self.entry_senha.focus())

        # ─── Campo: Senha ─────────────────────────────────────────
        tk.Label(
            card, text="Senha", font=FONTS["small_bold"],
            fg=COLORS["text_secondary"], bg=COLORS["bg_medium"], anchor="w"
        ).pack(fill="x")

        pw_frame = tk.Frame(card, bg=COLORS["bg_medium"])
        pw_frame.pack(fill="x", pady=(4, 4))

        self.var_senha = tk.StringVar()
        self.entry_senha = make_entry(
            pw_frame, textvariable=self.var_senha, show="●", width=27
        )
        self.entry_senha.pack(side="left", ipady=8, fill="x", expand=True)
        self.entry_senha.bind("<Return>", lambda e: self._do_login())

        # Toggle mostrar/ocultar senha
        self._show_pw = False
        self.btn_toggle = tk.Button(
            pw_frame, text="👁", bg=COLORS["bg_light"],
            fg=COLORS["text_secondary"], relief="flat",
            bd=0, padx=8, pady=8, font=FONTS["body"],
            cursor="hand2", command=self._toggle_password
        )
        self.btn_toggle.pack(side="left", padx=(4, 0))

        # ─── Botão Entrar ─────────────────────────────────────────
        btn = make_button(
            card, text="  Entrar  ", command=self._do_login,
            font=FONTS["body_bold"], pady=10
        )
        btn.pack(pady=(20, 8), fill="x")

        # ─── Mensagem de erro ─────────────────────────────────────
        self.lbl_error = tk.Label(
            card, text="", font=FONTS["small"],
            fg=COLORS["danger"], bg=COLORS["bg_medium"]
        )
        self.lbl_error.pack()

        # ─── Dica de credenciais padrão ───────────────────────────
        tk.Label(
            container,
            text="Credenciais padrão: admin / admin",
            font=FONTS["small"], fg=COLORS["text_muted"],
            bg=COLORS["bg_dark"]
        ).pack(pady=(14, 0))

        # Foca no campo de login
        entry_login.focus()

    def _toggle_password(self):
        """Alterna a visibilidade da senha."""
        self._show_pw = not self._show_pw
        self.entry_senha.config(show="" if self._show_pw else "●")
        self.btn_toggle.config(text="🙈" if self._show_pw else "👁")

    def _do_login(self):
        """Realiza a autenticação do usuário."""
        login_val = self.var_login.get().strip()
        senha_val = self.var_senha.get()

        # Validação básica
        if not login_val or not senha_val:
            self.lbl_error.config(text="⚠ Preencha o usuário e a senha.")
            return

        # Tenta autenticar
        user = auth.login(login_val, senha_val)

        if user:
            # Login bem-sucedido
            self.lbl_error.config(text="")
            self.var_login.set("")
            self.var_senha.set("")
            self.controller.set_current_user(user)
            self.navigate_to("menu")
        else:
            self.lbl_error.config(text="❌ Usuário ou senha incorretos.")
            self.entry_senha.delete(0, "end")
            self.entry_senha.focus()
