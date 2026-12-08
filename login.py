import tkinter as tk
from tkinter import messagebox

import database
from estilos import NARANJA, BLANCO, OSCURO, FUENTE, FUENTE_NEGRITA, boton


class Login(tk.Frame):
    def __init__(self, master, al_entrar):
        super().__init__(master, bg=NARANJA)
        self.al_entrar = al_entrar
        self.pack(fill="both", expand=True)

        tarjeta = tk.Frame(self, bg=BLANCO, padx=45, pady=35)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(tarjeta, text="UNIFRANZ", font=("Segoe UI", 30, "bold"),
                 fg=NARANJA, bg=BLANCO).pack()
        tk.Label(tarjeta, text="Sistema de Gestión Académica\nSede Santa Cruz",
                 font=FUENTE, fg=OSCURO, bg=BLANCO).pack(pady=(0, 20))

        tk.Label(tarjeta, text="Usuario", font=FUENTE_NEGRITA, bg=BLANCO,
                 fg=OSCURO, anchor="w").pack(fill="x")
        self.var_usuario = tk.StringVar()
        self.ent_usuario = tk.Entry(tarjeta, textvariable=self.var_usuario, font=FUENTE,
                                    width=28, relief="solid", bd=1)
        self.ent_usuario.pack(pady=(2, 10), ipady=4)

        tk.Label(tarjeta, text="Contraseña", font=FUENTE_NEGRITA, bg=BLANCO,
                 fg=OSCURO, anchor="w").pack(fill="x")
        self.var_clave = tk.StringVar()
        self.ent_clave = tk.Entry(tarjeta, textvariable=self.var_clave, font=FUENTE,
                                  show="*", width=28, relief="solid", bd=1)
        self.ent_clave.pack(pady=(2, 20), ipady=4)

        boton(tarjeta, "INGRESAR", self.ingresar).pack(fill="x")

        self.ent_usuario.focus()
        self.ent_usuario.bind("<Return>", lambda e: self.ent_clave.focus())
        self.ent_clave.bind("<Return>", lambda e: self.ingresar())

    def ingresar(self):
        try:
            usuario = database.validar_login(self.var_usuario.get(), self.var_clave.get())
        except ValueError as e:
            messagebox.showwarning("Datos incompletos", str(e))
            return
        if usuario is None:
            messagebox.showerror("Acceso denegado", "Usuario o contraseña incorrectos.")
            self.var_clave.set("")
            return
        self.al_entrar(usuario)
