import tkinter as tk

from vistas.login import VistaLogin
from vistas.panel_principal import PanelPrincipal


def limpiar_ventana(root):

    for widget in root.winfo_children():
        widget.destroy()


def mostrar_login(root):

    limpiar_ventana(root)

    root.title(
        "SICOVE - Inicio de sesión"
    )

    root.geometry(
        "520x520"
    )

    root.minsize(
        500,
        500
    )

    root.configure(
        bg="#e5e7eb"
    )

    VistaLogin(
        parent=root,
        al_iniciar_sesion=lambda usuario: mostrar_panel(
            root,
            usuario
        )
    )


def mostrar_panel(root, usuario):

    limpiar_ventana(root)

    PanelPrincipal(
        root=root,
        usuario=usuario,
        al_cerrar_sesion=lambda: mostrar_login(
            root
        )
    )


def main():

    root = tk.Tk()

    mostrar_login(
        root
    )

    root.mainloop()


if __name__ == "__main__":
    main()