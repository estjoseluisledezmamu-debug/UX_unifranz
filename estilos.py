import tkinter as tk
from tkinter import ttk

NARANJA = "#F57C00"
NARANJA_OSCURO = "#C25E00"
OSCURO = "#2B2B2B"
GRIS = "#FFF6EC"
BLANCO = "#FFFFFF"
FUENTE = ("Segoe UI", 10)
FUENTE_NEGRITA = ("Segoe UI", 10, "bold")
FUENTE_TITULO = ("Segoe UI", 16, "bold")


def aplicar_estilos(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Treeview", rowheight=26, font=FUENTE, background=BLANCO, fieldbackground=BLANCO)
    style.configure("Treeview.Heading", background=NARANJA, foreground=BLANCO, font=FUENTE_NEGRITA)
    style.map("Treeview.Heading", background=[("active", NARANJA_OSCURO)])
    style.map("Treeview", background=[("selected", NARANJA)], foreground=[("selected", BLANCO)])
    style.configure("TCombobox", padding=3)


def boton(parent, texto, comando, color=NARANJA, estado=tk.NORMAL):
    return tk.Button(parent, text=texto, command=comando, bg=color, fg=BLANCO,
                     activebackground=NARANJA_OSCURO, activeforeground=BLANCO,
                     relief="flat", font=FUENTE_NEGRITA, padx=12, pady=5,
                     cursor="hand2", state=estado, disabledforeground="#DDDDDD")


def titulo(parent, texto):
    return tk.Label(parent, text=texto, font=FUENTE_TITULO, fg=NARANJA, bg=GRIS)


def crear_tabla(parent, columnas):
    marco = tk.Frame(parent, bg=GRIS)
    marco.pack(fill="both", expand=True, pady=(8, 0))
    tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings",
                         selectmode="browse")
    for clave, texto, ancho in columnas:
        tabla.heading(clave, text=texto)
        tabla.column(clave, width=ancho, anchor="w")
    scroll = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=scroll.set)
    tabla.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return tabla
