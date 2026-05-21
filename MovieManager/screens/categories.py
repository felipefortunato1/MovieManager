"""
screens/categories.py
Tela de Gerenciamento de Categorias — UI 5
CRUD completo: Inserir, Editar, Excluir e Listar categorias.
"""

import tkinter as tk
from tkinter import ttk
from screens.base import BaseScreen
from utils.styles import (COLORS, FONTS, make_button, make_danger_button,
                           make_secondary_button, make_entry, make_treeview,
                           add_scrollbar)
from utils import helpers
from services import category_service


class CategoriesScreen(BaseScreen):
    """Tela de CRUD completo de categorias de filmes."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._edit_id = None  # ID da categoria em edição (None = novo)
        self._build_ui()

    def _build_ui(self):
        """Constrói a interface da tela de categorias."""

        # ─── Barra superior ────────────────────────────────────
        top_bar = tk.Frame(self, bg=COLORS["bg_dark"], pady=12)
        top_bar.pack(fill="x")

        make_secondary_button(
            top_bar, text="← Menu",
            command=lambda: self.navigate_to("menu"),
            padx=16, pady=6, font=FONTS["small_bold"]
        ).pack(side="left", padx=20)

        tk.Label(
            top_bar, text="🗂️  Gerenciar Categorias",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=10)

        # ─── Layout principal ──────────────────────────────────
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

        self.lbl_form_title = tk.Label(
            form_frame, text="Nova Categoria",
            font=FONTS["heading"], fg=COLORS["accent_light"],
            bg=COLORS["bg_dark"]
        )
        self.lbl_form_title.pack(anchor="w", pady=(0, 16))

        # Campo: Nome da categoria
        tk.Label(form_frame, text="Nome da Categoria *", font=FONTS["small_bold"],
                 fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
        self.var_nome = tk.StringVar()
        make_entry(form_frame, textvariable=self.var_nome, width=28).pack(
            pady=(4, 16), ipady=8, fill="x"
        )

        # Botão salvar (Insert / Update)
        self.btn_save = make_button(
            form_frame, text="➕  Adicionar",
            command=self._save, pady=10
        )
        self.btn_save.pack(fill="x")

        # Botão cancelar edição
        self.btn_cancel = make_secondary_button(
            form_frame, text="✖  Cancelar Edição",
            command=self._cancel_edit, pady=8
        )
        self.btn_cancel.pack(fill="x", pady=(6, 0))
        self.btn_cancel.pack_forget()  # Esconde inicialmente

        self.lbl_msg = tk.Label(
            form_frame, text="", font=FONTS["small"],
            fg=COLORS["success"], bg=COLORS["bg_dark"],
            wraplength=220
        )
        self.lbl_msg.pack(pady=(10, 0))

        # ─── Lista de categorias (direita) ─────────────────────
        list_frame = tk.Frame(main, bg=COLORS["bg_medium"])
        list_frame.pack(side="left", fill="both", expand=True)

        tk.Label(
            list_frame, text="Categorias Cadastradas",
            font=FONTS["heading"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(anchor="w", pady=(0, 10))

        # Contagem
        self.lbl_count = tk.Label(
            list_frame, text="", font=FONTS["small"],
            fg=COLORS["text_muted"], bg=COLORS["bg_medium"]
        )
        self.lbl_count.pack(anchor="w", pady=(0, 6))

        tree_frame = tk.Frame(list_frame, bg=COLORS["bg_medium"])
        tree_frame.pack(fill="both", expand=True)

        self.tree = make_treeview(
            tree_frame,
            columns=["id", "nome"],
            headings={"id": "ID", "nome": "Nome da Categoria"}
        )
        self.tree.column("id",   width=60,  anchor="center")
        self.tree.column("nome", width=300, anchor="w")
        self.tree.pack(side="left", fill="both", expand=True)

        # Duplo clique para editar
        self.tree.bind("<Double-1>", lambda e: self._start_edit())

        scrollbar = add_scrollbar(tree_frame, self.tree)
        scrollbar.pack(side="right", fill="y")

        # Ações abaixo
        actions = tk.Frame(list_frame, bg=COLORS["bg_medium"])
        actions.pack(fill="x", pady=(8, 0))

        make_button(
            actions, text="✏️  Editar Selecionada",
            command=self._start_edit, pady=8
        ).pack(side="left")

        make_danger_button(
            actions, text="🗑  Excluir",
            command=self._delete
        ).pack(side="left", padx=(10, 0))

        make_secondary_button(
            actions, text="🔄 Atualizar",
            command=self._load
        ).pack(side="left", padx=(10, 0))

    def _save(self):
        """Salva (insere ou atualiza) uma categoria."""
        nome = self.var_nome.get().strip()

        if not helpers.validate_not_empty(nome, field_names=["Nome da Categoria"]):
            return

        # Verifica duplicidade
        if category_service.category_name_exists(nome, exclude_id=self._edit_id):
            helpers.show_warning(f"Já existe uma categoria com o nome '{nome}'.")
            return

        try:
            if self._edit_id is None:
                # Insert
                category_service.create_category(nome)
                self.lbl_msg.config(text=f"✅ Categoria '{nome}' criada!", fg=COLORS["success"])
            else:
                # Update
                category_service.update_category(self._edit_id, nome)
                self.lbl_msg.config(text=f"✅ Categoria atualizada!", fg=COLORS["success"])
                self._cancel_edit()

            self.var_nome.set("")
            self._load()
        except Exception as e:
            self.lbl_msg.config(text=f"❌ Erro: {str(e)}", fg=COLORS["danger"])

    def _start_edit(self):
        """Carrega a categoria selecionada no formulário para edição."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione uma categoria para editar.")
            return

        item = self.tree.item(selected[0])
        self._edit_id = int(item["values"][0])
        nome_atual = item["values"][1]

        self.var_nome.set(nome_atual)
        self.lbl_form_title.config(text="✏️ Editar Categoria", fg=COLORS["warning"])
        self.btn_save.config(text="💾  Salvar Alteração")
        self.btn_cancel.pack(fill="x", pady=(6, 0))

    def _cancel_edit(self):
        """Cancela o modo de edição e volta para o estado padrão."""
        self._edit_id = None
        self.var_nome.set("")
        self.lbl_form_title.config(text="Nova Categoria", fg=COLORS["accent_light"])
        self.btn_save.config(text="➕  Adicionar")
        self.btn_cancel.pack_forget()
        self.lbl_msg.config(text="")

    def _delete(self):
        """Exclui a categoria selecionada."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione uma categoria para excluir.")
            return

        item = self.tree.item(selected[0])
        cat_id = int(item["values"][0])
        cat_nome = item["values"][1]

        if not helpers.confirm_delete(cat_nome):
            return

        try:
            category_service.delete_category(cat_id)
            self._load()
            self._cancel_edit()
            self.lbl_msg.config(
                text=f"✅ Categoria '{cat_nome}' excluída.", fg=COLORS["success"]
            )
        except Exception as e:
            helpers.show_error(f"Erro ao excluir: {str(e)}")

    def _load(self):
        """Carrega a lista de categorias do banco."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        cats = category_service.get_all_categories()
        for cat in cats:
            self.tree.insert("", "end", values=(cat.id, cat.nome))
        self.lbl_count.config(text=f"Total: {len(cats)} categorias")

    def on_show(self):
        """Recarrega dados ao entrar na tela."""
        self._load()
        self._cancel_edit()
