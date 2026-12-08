import tkinter as tk

import database
from estilos import aplicar_estilos
from login import Login
from principal import Principal


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("UNIFRANZ - Sistema de Gestión Académica")
        self.geometry("1050x650")
        self.minsize(950, 600)
        aplicar_estilos(self)
        self.mostrar_login()

    def _limpiar(self):
        for widget in self.winfo_children():
            widget.destroy()

    def mostrar_login(self):
        self._limpiar()
        Login(self, self.mostrar_principal)

    def mostrar_principal(self, usuario):
        self._limpiar()
        Principal(self, usuario, self.mostrar_login)


if __name__ == "__main__":
    database.crear_tablas()
    App().mainloop()
