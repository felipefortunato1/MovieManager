"""
screens/export.py
Tela de Exportação de Dados — UI 10
Exporta todos os dados do banco para JSON compactado em ZIP.
"""

import tkinter as tk
from tkinter import filedialog
import threading
from screens.base import BaseScreen
from utils.styles import (COLORS, FONTS, make_button, make_secondary_button,
                           make_separator)
from utils import helpers
from services import backup


class ExportScreen(BaseScreen):
    """Tela para exportar todos os dados do sistema em JSON + ZIP."""

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.config(bg=COLORS["bg_medium"])
        self._preview = {}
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
            top_bar, text="💾  Exportar Dados",
            font=FONTS["subtitle"], fg=COLORS["text_primary"],
            bg=COLORS["bg_dark"]
        ).pack(side="left", padx=10)

        # ─── Conteúdo centralizado ─────────────────────────────
        content = tk.Frame(self, bg=COLORS["bg_medium"])
        content.place(relx=0.5, rely=0.5, anchor="center")

        # Ícone
        tk.Label(
            content, text="📦", font=("Segoe UI Emoji", 64),
            bg=COLORS["bg_medium"], fg=COLORS["teal"]
        ).pack()

        tk.Label(
            content, text="Exportar Banco de Dados",
            font=FONTS["title"], fg=COLORS["text_primary"],
            bg=COLORS["bg_medium"]
        ).pack(pady=(0, 4))

        tk.Label(
            content,
            text="Todos os dados serão exportados em formato JSON e compactados em um arquivo ZIP.",
            font=FONTS["body"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"], wraplength=500, justify="center"
        ).pack(pady=(0, 24))

        make_separator(content, COLORS["border"]).pack(fill="x", pady=4)

        # ─── Prévia do que será exportado ─────────────────────
        tk.Label(
            content, text="Conteúdo do Backup:",
            font=FONTS["heading"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"]
        ).pack(pady=(16, 8))

        preview_frame = tk.Frame(content, bg=COLORS["bg_dark"], padx=30, pady=20)
        preview_frame.pack()

        self.lbl_usuarios   = tk.Label(preview_frame, text="", font=FONTS["body"],
                                        fg=COLORS["text_primary"], bg=COLORS["bg_dark"])
        self.lbl_categorias = tk.Label(preview_frame, text="", font=FONTS["body"],
                                        fg=COLORS["text_primary"], bg=COLORS["bg_dark"])
        self.lbl_filmes     = tk.Label(preview_frame, text="", font=FONTS["body"],
                                        fg=COLORS["text_primary"], bg=COLORS["bg_dark"])

        for lbl in [self.lbl_usuarios, self.lbl_categorias, self.lbl_filmes]:
            lbl.pack(anchor="w", pady=2)

        make_separator(content, COLORS["border"]).pack(fill="x", pady=16)

        # ─── Botão de exportar ─────────────────────────────────
        make_button(
            content, text="💾  Exportar para ZIP",
            command=self._export,
            padx=30, pady=14,
            font=FONTS["subtitle"]
        ).pack()

        self.lbl_status = tk.Label(
            content, text="", font=FONTS["body"],
            fg=COLORS["success"], bg=COLORS["bg_medium"],
            wraplength=500, justify="center"
        )
        self.lbl_status.pack(pady=(12, 0))

        # ─── Seção de importação de ZIP ────────────────────────
        make_separator(content, COLORS["border"]).pack(fill="x", pady=20)

        tk.Label(
            content, text="📥  Restaurar Backup",
            font=FONTS["heading"], fg=COLORS["warning"],
            bg=COLORS["bg_medium"]
        ).pack()

        tk.Label(
            content,
            text="Importa dados de um arquivo ZIP de backup gerado por este sistema.",
            font=FONTS["small"], fg=COLORS["text_secondary"],
            bg=COLORS["bg_medium"], wraplength=500
        ).pack(pady=(4, 12))

        make_button(
            content, text="📂  Selecionar ZIP para Importar",
            command=self._import_zip,
            padx=20, pady=10,
            bg=COLORS["warning"]
        ).pack()

        self.lbl_import_status = tk.Label(
            content, text="", font=FONTS["body"],
            fg=COLORS["success"], bg=COLORS["bg_medium"],
            wraplength=500
        )
        self.lbl_import_status.pack(pady=(8, 0))

    def _export(self):
        """Abre diálogo para salvar o ZIP e realiza a exportação."""
        output_path = filedialog.asksaveasfilename(
            defaultextension=".zip",
            filetypes=[("Arquivo ZIP", "*.zip"), ("Todos os arquivos", "*.*")],
            initialfile="backup_moviemanager.zip",
            title="Salvar Backup como..."
        )
        if not output_path:
            return  # Usuário cancelou

        self.lbl_status.config(text="⏳ Exportando...", fg=COLORS["warning"])
        self.update()

        def task():
            try:
                backup.export_to_json_zip(output_path)
                self.after(0, lambda: self.lbl_status.config(
                    text=f"✅ Backup exportado com sucesso!\n📁 {output_path}",
                    fg=COLORS["success"]
                ))
            except Exception as e:
                self.after(0, lambda: self.lbl_status.config(
                    text=f"❌ Erro ao exportar: {str(e)}",
                    fg=COLORS["danger"]
                ))

        threading.Thread(target=task, daemon=True).start()

    def _import_zip(self):
        """Abre diálogo para selecionar ZIP e restaura os dados."""
        zip_path = filedialog.askopenfilename(
            filetypes=[("Arquivo ZIP", "*.zip"), ("Todos os arquivos", "*.*")],
            title="Selecionar Arquivo de Backup..."
        )
        if not zip_path:
            return

        self.lbl_import_status.config(text="⏳ Importando...", fg=COLORS["warning"])
        self.update()

        def task():
            try:
                counts = backup.import_from_json_zip(zip_path)
                msg = (
                    f"✅ Importação concluída!\n"
                    f"  🗂️ Categorias: {counts['categorias']}\n"
                    f"  🎬 Filmes: {counts['filmes']}\n"
                    f"  ⚠️ Erros: {counts['erros']}"
                )
                self.after(0, lambda: self.lbl_import_status.config(
                    text=msg, fg=COLORS["success"]
                ))
                self.after(0, self._refresh_preview)
            except Exception as e:
                self.after(0, lambda: self.lbl_import_status.config(
                    text=f"❌ Erro: {str(e)}", fg=COLORS["danger"]
                ))

        threading.Thread(target=task, daemon=True).start()

    def _refresh_preview(self):
        """Atualiza a prévia com os totais do banco."""
        preview = backup.get_export_preview()
        self.lbl_usuarios.config(
            text=f"👥  Usuários:    {preview['usuarios']} registro(s)"
        )
        self.lbl_categorias.config(
            text=f"🗂️  Categorias:  {preview['categorias']} registro(s)"
        )
        self.lbl_filmes.config(
            text=f"🎬  Filmes:      {preview['filmes']} registro(s)"
        )

    def on_show(self):
        """Recarrega dados ao entrar na tela."""
        self._refresh_preview()
        self.lbl_status.config(text="")
        self.lbl_import_status.config(text="")
