"""
main.py
Ponto de entrada do sistema MovieManager.
Inicializa o banco de dados, configura a janela principal e
registra todas as telas no controlador de navegação.
"""

import tkinter as tk
import sys
import os

# Garante que o diretório raiz do projeto esteja no PATH de importações
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ─── Inicialização do Banco de Dados ──────────────────────────
from database.connection import init_database
init_database()

# ─── Importações das telas e utilitários ──────────────────────
from utils.styles import COLORS, FONTS, apply_global_styles
from screens.base import AppController

from screens.login         import LoginScreen
from screens.register_user import RegisterUserScreen
from screens.menu          import MenuScreen
from screens.about         import AboutScreen
from screens.categories    import CategoriesScreen
from screens.movies        import MoviesScreen
from screens.search        import SearchScreen
from screens.details       import DetailsScreen
from screens.import_api    import ImportAPIScreen
from screens.export        import ExportScreen


class MovieManagerApp:
    """
    Classe principal da aplicação MovieManager.
    Configura a janela Tkinter, aplica estilos globais e
    registra todas as telas no controlador.
    """

    APP_TITLE   = "MovieManager — Sistema de Catálogo de Filmes"
    WIN_WIDTH   = 1200
    WIN_HEIGHT  = 750
    MIN_WIDTH   = 900
    MIN_HEIGHT  = 600

    def __init__(self):
        # ─── Configuração da janela raiz ───────────────────────
        self.root = tk.Tk()
        self.root.title(self.APP_TITLE)
        self.root.geometry(f"{self.WIN_WIDTH}x{self.WIN_HEIGHT}")
        self.root.minsize(self.MIN_WIDTH, self.MIN_HEIGHT)
        self.root.configure(bg=COLORS["bg_dark"])

        # Centraliza a janela na tela
        self._center_window()

        # Ícone da janela (emoji fallback)
        try:
            self.root.iconbitmap(default="")
        except Exception:
            pass

        # ─── Aplica estilos ttk globais ────────────────────────
        apply_global_styles(self.root)

        # ─── Container principal (onde as telas são empilhadas) ─
        self.container = tk.Frame(self.root, bg=COLORS["bg_dark"])
        self.container.pack(fill="both", expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # ─── Controlador de navegação ──────────────────────────
        self.controller = AppController(self.root)

        # Sobrescreve show_screen para suportar kwargs (ex: movie_id)
        self._setup_controller()

        # ─── Registra todas as telas ───────────────────────────
        self._register_screens()

        # ─── Exibe a tela de login ─────────────────────────────
        self.controller.show_screen("login")

    def _center_window(self):
        """Centraliza a janela na tela do usuário."""
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - self.WIN_WIDTH) // 2
        y = (sh - self.WIN_HEIGHT) // 2
        self.root.geometry(f"{self.WIN_WIDTH}x{self.WIN_HEIGHT}+{x}+{y}")

    def _setup_controller(self):
        """
        Estende o controlador para suportar argumentos extras no show_screen.
        Necessário para a tela de Detalhes que precisa receber o movie_id.
        """
        original_show = self.controller.show_screen

        def extended_show(name: str, **kwargs):
            screen = self.controller.screens.get(name)
            if screen is None:
                return
            screen.lift()
            # Chama on_show com kwargs se houver argumentos extras
            if kwargs:
                screen.on_show(**kwargs)
            else:
                screen.on_show()

        self.controller.show_screen = extended_show

    def _register_screens(self):
        """Instancia e registra todas as 10 telas no controlador."""
        screens_map = {
            "login":         LoginScreen,
            "register_user": RegisterUserScreen,
            "menu":          MenuScreen,
            "about":         AboutScreen,
            "categories":    CategoriesScreen,
            "movies":        MoviesScreen,
            "search":        SearchScreen,
            "details":       DetailsScreen,
            "import_api":    ImportAPIScreen,
            "export":        ExportScreen,
        }

        for name, ScreenClass in screens_map.items():
            screen = ScreenClass(self.container, self.controller)
            screen.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.controller.screens[name] = screen

        print(f"[APP] {len(screens_map)} telas registradas com sucesso.")

    def run(self):
        """Inicia o loop principal do Tkinter."""
        self.root.mainloop()


# ─── Ponto de entrada ──────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("  🎬  MovieManager — Sistema de Catálogo de Filmes")
    print("=" * 55)
    print(f"  Python: {sys.version.split()[0]}")
    print(f"  Tkinter: ok")
    print("=" * 55)

    app = MovieManagerApp()
    app.run()
