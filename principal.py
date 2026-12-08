import tkinter as tk

import database
from estilos import (NARANJA, OSCURO, GRIS, BLANCO, FUENTE, FUENTE_NEGRITA,
                     titulo)
from estudiantes import ModuloEstudiantes
from materias import ModuloMaterias
from inscripciones import ModuloInscripciones


class Inicio(tk.Frame):
    def __init__(self, master, rol):
        super().__init__(master, bg=GRIS)
        titulo(self, "Panel de inicio").pack(anchor="w", pady=(0, 15))

        datos = database.totales()
        tarjetas = [("Estudiantes", datos["estudiantes"]), ("Materias", datos["materias"]),
                    ("Carreras", datos["carreras"]), ("Promedio general", datos["promedio"])]
        fila = tk.Frame(self, bg=GRIS)
        fila.pack(fill="x")
        for i, (texto, valor) in enumerate(tarjetas):
            tarjeta = tk.Frame(fila, bg=BLANCO, padx=20, pady=18,
                               highlightbackground=NARANJA, highlightthickness=2)
            tarjeta.grid(row=0, column=i, padx=8, sticky="nsew")
            fila.columnconfigure(i, weight=1)
            tk.Label(tarjeta, text=str(valor), font=("Segoe UI", 28, "bold"),
                     fg=NARANJA, bg=BLANCO).pack()
            tk.Label(tarjeta, text=texto, font=FUENTE_NEGRITA, fg=OSCURO, bg=BLANCO).pack()

        permisos = ("Como administrador puede crear, modificar, eliminar y consultar todo."
                    if rol == "administrador" else
                    "Como docente puede consultar la información y registrar notas.")
        tk.Label(self, text=permisos, font=FUENTE, fg=OSCURO, bg=GRIS).pack(anchor="w", pady=25)


class Principal(tk.Frame):
    def __init__(self, master, usuario, al_cerrar_sesion):
        super().__init__(master, bg=GRIS)
        self.rol = usuario[2]
        self.al_cerrar_sesion = al_cerrar_sesion
        self.pack(fill="both", expand=True)

        cabecera = tk.Frame(self, bg=NARANJA, height=55)
        cabecera.pack(fill="x")
        tk.Label(cabecera, text="UNIFRANZ  |  Sistema de Gestión Académica",
                 font=("Segoe UI", 14, "bold"), fg=BLANCO, bg=NARANJA).pack(side="left", padx=15, pady=12)
        tk.Label(cabecera, text=f"{usuario[1]}  ({self.rol})", font=FUENTE_NEGRITA,
                 fg=BLANCO, bg=NARANJA).pack(side="right", padx=15)

        menu = tk.Frame(self, bg=OSCURO, width=200)
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)
        opciones = [("Inicio", lambda: self.mostrar(Inicio)),
                    ("Estudiantes", lambda: self.mostrar(ModuloEstudiantes)),
                    ("Materias", lambda: self.mostrar(ModuloMaterias)),
                    ("Inscripciones y notas", lambda: self.mostrar(ModuloInscripciones))]
        for texto, comando in opciones:
            self._boton_menu(menu, texto, comando).pack(fill="x", pady=1)
        self._boton_menu(menu, "Cerrar sesión", self.al_cerrar_sesion).pack(side="bottom", fill="x", pady=10)

        self.contenido = tk.Frame(self, bg=GRIS, padx=20, pady=15)
        self.contenido.pack(side="left", fill="both", expand=True)
        self.mostrar(Inicio)

    def _boton_menu(self, padre, texto, comando):
        return tk.Button(padre, text=texto, command=comando, bg=OSCURO, fg=BLANCO,
                         activebackground=NARANJA, activeforeground=BLANCO, relief="flat",
                         font=FUENTE_NEGRITA, anchor="w", padx=18, pady=12, cursor="hand2")

    def mostrar(self, clase_modulo):
        for widget in self.contenido.winfo_children():
            widget.destroy()
        clase_modulo(self.contenido, self.rol).pack(fill="both", expand=True)
