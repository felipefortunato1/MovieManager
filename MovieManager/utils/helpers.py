"""
utils/helpers.py
Funções auxiliares de validação e formatação usadas em todo o projeto.
"""

import re
from tkinter import messagebox


def validate_not_empty(*values: str, field_names: list = None) -> bool:
    """
    Verifica se os valores fornecidos não estão vazios.
    :param values: strings a validar
    :param field_names: nomes dos campos (para mensagem de erro)
    :return: True se todos preenchidos, False caso contrário
    """
    for i, val in enumerate(values):
        if not val or not str(val).strip():
            field = field_names[i] if field_names and i < len(field_names) else f"Campo {i+1}"
            messagebox.showwarning("Campo Obrigatório", f"O campo '{field}' é obrigatório.")
            return False
    return True


def validate_login(login: str) -> bool:
    """
    Valida o formato do login: apenas letras, números e underscores,
    entre 3 e 30 caracteres.
    """
    if not re.match(r"^[a-zA-Z0-9_]{3,30}$", login):
        messagebox.showwarning(
            "Login Inválido",
            "O login deve ter entre 3 e 30 caracteres\n"
            "e conter apenas letras, números ou underscores."
        )
        return False
    return True


def validate_password(password: str, min_length: int = 4) -> bool:
    """Valida o tamanho mínimo da senha."""
    if len(password) < min_length:
        messagebox.showwarning(
            "Senha Inválida",
            f"A senha deve ter pelo menos {min_length} caracteres."
        )
        return False
    return True


def confirm_delete(item_name: str) -> bool:
    """
    Exibe um diálogo de confirmação antes de excluir um item.
    :return: True se confirmado, False caso contrário
    """
    return messagebox.askyesno(
        "Confirmar Exclusão",
        f"Deseja realmente excluir '{item_name}'?\n"
        "Esta ação não pode ser desfeita."
    )


def show_success(message: str, title: str = "Sucesso"):
    """Exibe uma mensagem de sucesso."""
    messagebox.showinfo(title, message)


def show_error(message: str, title: str = "Erro"):
    """Exibe uma mensagem de erro."""
    messagebox.showerror(title, message)


def show_warning(message: str, title: str = "Atenção"):
    """Exibe um aviso."""
    messagebox.showwarning(title, message)


def truncate(text: str, max_length: int = 50) -> str:
    """Trunca um texto para o comprimento máximo, adicionando '...'."""
    if not text:
        return ""
    return text if len(text) <= max_length else text[:max_length - 3] + "..."


def format_imdb(rating: str) -> str:
    """Formata a nota IMDB para exibição."""
    if not rating or rating == "N/A":
        return "—"
    try:
        return f"⭐ {float(rating):.1f}/10"
    except ValueError:
        return rating
