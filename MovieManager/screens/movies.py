"""
screens/movies.py
Tela de Gerenciamento de Filmes — UI 6
CRUD completo: Inserir, Editar, Excluir e Listar filmes.
"""

import tkinter as tk
from tkinter import ttk
from screens.base import BaseScreen
from utils.styles import (COLORS, FONTS, make_button, make_danger_button,
                           make_secondary_button, make_entry, make_treeview,
                           add_scrollbar)
from utils import helpers
from services import movie_service, category_service


class MoviesScreen(BaseScreen):
    """Tela de CRUD completo de filmes e séries."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._edit_id = None
        self._categories = []   # cache das categorias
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
            top_bar, text="🎬  Gerenciar Filmes",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=10)

        # ─── Layout principal ──────────────────────────────────
        paned = tk.PanedWindow(self, orient="horizontal",
                               bg=COLORS["bg_medium"], sashwidth=6,
                               sashrelief="flat", sashpad=2)
        paned.pack(fill="both", expand=True, padx=10, pady=10)

        # ─── Formulário (esquerda) ─────────────────────────────
        form_outer = tk.Frame(paned, bg=COLORS["bg_medium"])
        paned.add(form_outer, minsize=300)

        form_frame = tk.Frame(
            form_outer, bg=COLORS["bg_dark"],
            padx=24, pady=20,
            highlightthickness=1,
            highlightbackground=COLORS["border"]
        )
        form_frame.pack(fill="both", expand=True)

        self.lbl_form_title = tk.Label(
            form_frame, text="Novo Filme",
            font=FONTS["heading"], fg=COLORS["accent_light"],
            bg=COLORS["bg_dark"]
        )
        self.lbl_form_title.pack(anchor="w", pady=(0, 14))

        def add_field(label_text, var, show=""):
            tk.Label(form_frame, text=label_text, font=FONTS["small_bold"],
                     fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
            entry = make_entry(form_frame, textvariable=var, show=show, width=32)
            entry.pack(pady=(3, 10), ipady=7, fill="x")
            return entry

        # Campos do formulário
        self.var_titulo = tk.StringVar()
        add_field("Título *", self.var_titulo)

        # Categoria (combobox)
        tk.Label(form_frame, text="Categoria *", font=FONTS["small_bold"],
                 fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
        self.var_categoria = tk.StringVar()
        self.combo_cat = ttk.Combobox(
            form_frame, textvariable=self.var_categoria,
            state="readonly", font=FONTS["body"],
            style="Custom.TCombobox"
        )
        self.combo_cat.pack(pady=(3, 10), fill="x", ipady=5)

        self.var_ano    = tk.StringVar()
        self.var_genero = tk.StringVar()
        self.var_imdb   = tk.StringVar()
        add_field("Ano", self.var_ano)
        add_field("Gênero", self.var_genero)
        add_field("Nota IMDB", self.var_imdb)

        tk.Label(form_frame, text="Sinopse / Descrição", font=FONTS["small_bold"],
                 fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]).pack(anchor="w")
        self.txt_descricao = tk.Text(
            form_frame, height=5, width=32,
            bg=COLORS["bg_light"], fg=COLORS["text_primary"],
            insertbackground=COLORS["text_primary"],
            relief="flat", bd=0, font=FONTS["body"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["border_focus"],
            wrap="word"
        )
        self.txt_descricao.pack(pady=(3, 14), fill="x")

        # Botões
        self.btn_save = make_button(
            form_frame, text="➕  Salvar Filme",
            command=self._save, pady=9
        )
        self.btn_save.pack(fill="x")

        self.btn_cancel = make_secondary_button(
            form_frame, text="✖  Cancelar Edição",
            command=self._cancel_edit, pady=8
        )
        self.btn_cancel.pack(fill="x", pady=(6, 0))
        self.btn_cancel.pack_forget()

        self.lbl_msg = tk.Label(
            form_frame, text="", font=FONTS["small"],
            fg=COLORS["success"], bg=COLORS["bg_dark"], wraplength=260
        )
        self.lbl_msg.pack(pady=(8, 0))

        # ─── Lista de filmes (direita) ─────────────────────────
        list_outer = tk.Frame(paned, bg=COLORS["bg_medium"])
        paned.add(list_outer, minsize=400)

        tk.Label(
            list_outer, text="Filmes Cadastrados",
            font=FONTS["heading"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(anchor="w", pady=(0, 6))

        self.lbl_count = tk.Label(
            list_outer, text="", font=FONTS["small"],
            fg=COLORS["text_muted"], bg=COLORS["bg_medium"]
        )
        self.lbl_count.pack(anchor="w", pady=(0, 6))

        tree_frame = tk.Frame(list_outer, bg=COLORS["bg_medium"])
        tree_frame.pack(fill="both", expand=True)

        self.tree = make_treeview(
            tree_frame,
            columns=["id", "titulo", "categoria", "ano", "imdb"],
            headings={
                "id": "ID", "titulo": "Título",
                "categoria": "Categoria", "ano": "Ano", "imdb": "IMDB"
            }
        )
        self.tree.column("id",        width=45,  anchor="center")
        self.tree.column("titulo",    width=220, anchor="w")
        self.tree.column("categoria", width=120, anchor="w")
        self.tree.column("ano",       width=60,  anchor="center")
        self.tree.column("imdb",      width=70,  anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._view_details())

        scrollbar = add_scrollbar(tree_frame, self.tree)
        scrollbar.pack(side="right", fill="y")

        # Ações
        actions = tk.Frame(list_outer, bg=COLORS["bg_medium"])
        actions.pack(fill="x", pady=(8, 0))

        make_button(
            actions, text="👁 Ver Detalhes",
            command=self._view_details, pady=7
        ).pack(side="left")

        make_button(
            actions, text="✏️  Editar",
            command=self._start_edit, pady=7,
            bg=COLORS["warning"]
        ).pack(side="left", padx=(8, 0))

        make_danger_button(
            actions, text="🗑  Excluir",
            command=self._delete
        ).pack(side="left", padx=(8, 0))

        make_secondary_button(
            actions, text="🔄",
            command=self._load, padx=10
        ).pack(side="left", padx=(8, 0))

    def _save(self):
        """Salva (insere ou atualiza) um filme."""
        titulo  = self.var_titulo.get().strip()
        cat_str = self.var_categoria.get()
        ano     = self.var_ano.get().strip()
        genero  = self.var_genero.get().strip()
        imdb    = self.var_imdb.get().strip()
        descricao = self.txt_descricao.get("1.0", "end").strip()

        if not helpers.validate_not_empty(titulo, field_names=["Título"]):
            return
        if not cat_str:
            helpers.show_warning("Selecione uma categoria.", "Campo Obrigatório")
            return

        # Encontra o ID da categoria
        cat = next((c for c in self._categories if c.nome == cat_str), None)
        if not cat:
            helpers.show_error("Categoria inválida.")
            return

        try:
            if self._edit_id is None:
                movie_service.create_movie(titulo, cat.id, ano, genero, imdb, descricao)
                self.lbl_msg.config(text=f"✅ Filme '{titulo[:30]}' cadastrado!", fg=COLORS["success"])
            else:
                movie_service.update_movie(self._edit_id, titulo, cat.id, ano, genero, imdb, descricao)
                self.lbl_msg.config(text="✅ Filme atualizado!", fg=COLORS["success"])
                self._cancel_edit()

            self._clear_form()
            self._load()
        except Exception as e:
            self.lbl_msg.config(text=f"❌ Erro: {str(e)}", fg=COLORS["danger"])

    def _start_edit(self):
        """Carrega o filme selecionado no formulário para edição."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione um filme para editar.")
            return

        movie_id = int(self.tree.item(selected[0])["values"][0])
        movie = movie_service.get_movie_by_id(movie_id)
        if not movie:
            return

        self._edit_id = movie.id
        self.var_titulo.set(movie.titulo)
        self.var_ano.set(movie.ano)
        self.var_genero.set(movie.genero)
        self.var_imdb.set(movie.imdb)
        self.txt_descricao.delete("1.0", "end")
        self.txt_descricao.insert("1.0", movie.descricao)

        # Seleciona a categoria no combobox
        if movie.categoria_nome:
            self.var_categoria.set(movie.categoria_nome)

        self.lbl_form_title.config(text="✏️ Editar Filme", fg=COLORS["warning"])
        self.btn_save.config(text="💾  Salvar Alteração")
        self.btn_cancel.pack(fill="x", pady=(6, 0))

    def _cancel_edit(self):
        """Cancela o modo de edição."""
        self._edit_id = None
        self._clear_form()
        self.lbl_form_title.config(text="Novo Filme", fg=COLORS["accent_light"])
        self.btn_save.config(text="➕  Salvar Filme")
        self.btn_cancel.pack_forget()
        self.lbl_msg.config(text="")

    def _clear_form(self):
        """Limpa todos os campos do formulário."""
        self.var_titulo.set("")
        self.var_categoria.set("")
        self.var_ano.set("")
        self.var_genero.set("")
        self.var_imdb.set("")
        self.txt_descricao.delete("1.0", "end")

    def _delete(self):
        """Exclui o filme selecionado."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione um filme para excluir.")
            return

        item = self.tree.item(selected[0])
        movie_id = int(item["values"][0])
        titulo = item["values"][1]

        if not helpers.confirm_delete(titulo):
            return

        try:
            movie_service.delete_movie(movie_id)
            self._load()
            self.lbl_msg.config(text=f"✅ Filme excluído.", fg=COLORS["success"])
        except Exception as e:
            helpers.show_error(f"Erro: {str(e)}")

    def _view_details(self):
        """Abre a tela de detalhes do filme selecionado."""
        selected = self.tree.selection()
        if not selected:
            helpers.show_warning("Selecione um filme para ver os detalhes.")
            return
        movie_id = int(self.tree.item(selected[0])["values"][0])
        self.controller.show_screen("details", movie_id=movie_id)

    def _load(self):
        """Carrega a lista de filmes e atualiza o combobox de categorias."""
        # Atualiza categorias
        self._categories = category_service.get_all_categories()
        self.combo_cat["values"] = [c.nome for c in self._categories]

        # Atualiza lista
        for item in self.tree.get_children():
            self.tree.delete(item)
        movies = movie_service.get_all_movies()
        for m in movies:
            imdb_str = m.imdb if m.imdb and m.imdb != "N/A" else "—"
            self.tree.insert("", "end", values=(
                m.id, m.titulo, m.categoria_nome or "—", m.ano or "—", imdb_str
            ))
        self.lbl_count.config(text=f"Total: {len(movies)} filmes")

    def on_show(self):
        """Recarrega dados ao entrar na tela."""
        self._load()
        self._cancel_edit()
