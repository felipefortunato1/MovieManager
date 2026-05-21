"""
screens/base.py
Classe base para todas as telas do sistema.
Fornece o mecanismo de navegação entre telas (frame stacking).
"""

import tkinter as tk
from utils.styles import COLORS


class BaseScreen(tk.Frame):
    """
    Classe base abstrata para todas as telas do MovieManager.
    Cada tela herda desta classe e recebe uma referência ao controlador
    de navegação (controller) para poder navegar para outras telas.
    """

    def __init__(self, parent: tk.Widget, controller, **kwargs):
        """
        :param parent: widget pai (normalmente o container principal do App)
        :param controller: instância do App com o método show_screen()
        """
        super().__init__(parent, bg=COLORS["bg_medium"], **kwargs)
        self.controller = controller

    def on_show(self):
        """
        Chamado sempre que a tela é exibida.
        Sobrescreva nas subclasses para recarregar dados ao entrar na tela.
        """
        pass

    def navigate_to(self, screen_name: str, **kwargs):
        """Navega para outra tela pelo nome."""
        self.controller.show_screen(screen_name, **kwargs)


class AppController:
    """
    Controlador central de navegação do aplicativo.
    Gerencia quais frames (telas) estão carregados e qual está visível.
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self.screens: dict[str, BaseScreen] = {}
        self.current_user = None  # Usuário logado

    def register_screen(self, name: str, screen: BaseScreen):
        """Registra uma tela no controlador."""
        self.screens[name] = screen
        screen.place(relx=0, rely=0, relwidth=1, relheight=1)

    def show_screen(self, name: str, **kwargs):
        """
        Exibe a tela com o nome fornecido, escondendo as demais.
        Chama o método on_show() da tela para recarregar dados.
        """
        if name not in self.screens:
            raise ValueError(f"Tela '{name}' não encontrada.")

        # Eleva a tela atual para o topo
        screen = self.screens[name]
        screen.lift()
        screen.on_show()

    def get_current_user(self):
        """Retorna o usuário logado."""
        return self.current_user

    def set_current_user(self, user):
        """Define o usuário logado."""
        self.current_user = user

    def logout(self):
        """Faz logout e retorna para a tela de login."""
        self.current_user = None
        self.show_screen("login")
