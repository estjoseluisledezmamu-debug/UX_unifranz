import tkinter as tk
from tkinter import ttk, messagebox

import database
from estilos import GRIS, OSCURO, FUENTE, FUENTE_NEGRITA, boton, titulo, crear_tabla


class ModuloEstudiantes(tk.Frame):
    def __init__(self, master, rol):
        super().__init__(master, bg=GRIS)
        self.es_admin = (rol == "administrador")
        self.id_sel = None
        carreras = database.listar_carreras()
        self.mapa_carreras = {nombre: id_ for id_, nombre in carreras}

        titulo(self, "Estudiantes").pack(anchor="w")

        self.var_nombre = tk.StringVar()
        self.var_apellido = tk.StringVar()
        self.var_correo = tk.StringVar()
        self.var_carrera = tk.StringVar()
        if self.es_admin:
            form = tk.LabelFrame(self, text=" Datos del estudiante ", bg=GRIS, font=FUENTE_NEGRITA,
                                 fg=OSCURO, padx=10, pady=8)
            form.pack(fill="x", pady=8)
            campos = [("Nombre", self.var_nombre), ("Apellido", self.var_apellido),
                      ("Correo", self.var_correo)]
            for i, (texto, var) in enumerate(campos):
                tk.Label(form, text=texto, bg=GRIS, font=FUENTE).grid(row=i // 2, column=(i % 2) * 2,
                                                                      sticky="e", padx=5, pady=4)
                tk.Entry(form, textvariable=var, font=FUENTE, width=30).grid(
                    row=i // 2, column=(i % 2) * 2 + 1, padx=5, pady=4)
            tk.Label(form, text="Carrera", bg=GRIS, font=FUENTE).grid(row=1, column=2, sticky="e", padx=5)
            ttk.Combobox(form, textvariable=self.var_carrera, values=list(self.mapa_carreras),
                         state="readonly", width=28).grid(row=1, column=3, padx=5)

            botones = tk.Frame(form, bg=GRIS)
            botones.grid(row=2, column=0, columnspan=4, pady=(8, 0))
            boton(botones, "Guardar", self.guardar).pack(side="left", padx=4)
            boton(botones, "Modificar", self.modificar, color=OSCURO).pack(side="left", padx=4)
            boton(botones, "Eliminar", self.eliminar, color="#7A7A7A").pack(side="left", padx=4)
            boton(botones, "Limpiar", self.limpiar, color="#7A7A7A").pack(side="left", padx=4)

        buscador = tk.Frame(self, bg=GRIS)
        buscador.pack(fill="x", pady=(6, 0))
        tk.Label(buscador, text="Buscar:", bg=GRIS, font=FUENTE_NEGRITA).pack(side="left")
        self.var_buscar = tk.StringVar()
        entrada = tk.Entry(buscador, textvariable=self.var_buscar, font=FUENTE, width=40)
        entrada.pack(side="left", padx=8)
        entrada.bind("<KeyRelease>", lambda e: self.cargar())

        self.tabla = crear_tabla(self, [("id", "ID", 50), ("nombre", "Nombre", 150),
                                        ("apellido", "Apellido", 150), ("correo", "Correo", 250),
                                        ("carrera", "Carrera", 200)])
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.cargar()

    def cargar(self):
        self.tabla.delete(*self.tabla.get_children())
        for f in database.listar_estudiantes(self.var_buscar.get()):
            self.tabla.insert("", "end", values=(f[0], f[1], f[2], f[3], f[5]))

    def seleccionar(self, event=None):
        seleccion = self.tabla.selection()
        if not seleccion or not self.es_admin:
            return
        v = self.tabla.item(seleccion[0], "values")
        self.id_sel = int(v[0])
        self.var_nombre.set(v[1])
        self.var_apellido.set(v[2])
        self.var_correo.set(v[3])
        self.var_carrera.set(v[4])

    def limpiar(self):
        self.id_sel = None
        for var in (self.var_nombre, self.var_apellido, self.var_correo, self.var_carrera):
            var.set("")
        self.tabla.selection_remove(self.tabla.selection())

    def _id_carrera(self):
        return self.mapa_carreras.get(self.var_carrera.get())

    def guardar(self):
        try:
            database.guardar_estudiante(self.var_nombre.get(), self.var_apellido.get(),
                                        self.var_correo.get(), self._id_carrera())
        except ValueError as e:
            messagebox.showwarning("Validación", str(e))
            return
        messagebox.showinfo("Éxito", "Estudiante guardado correctamente.")
        self.limpiar()
        self.cargar()

    def modificar(self):
        if self.id_sel is None:
            messagebox.showwarning("Atención", "Seleccione un estudiante de la tabla.")
            return
        try:
            database.modificar_estudiante(self.id_sel, self.var_nombre.get(), self.var_apellido.get(),
                                          self.var_correo.get(), self._id_carrera())
        except ValueError as e:
            messagebox.showwarning("Validación", str(e))
            return
        messagebox.showinfo("Éxito", "Estudiante modificado correctamente.")
        self.limpiar()
        self.cargar()

    def eliminar(self):
        if self.id_sel is None:
            messagebox.showwarning("Atención", "Seleccione un estudiante de la tabla.")
            return
        if not messagebox.askyesno("Confirmar eliminación",
                                   "¿Seguro que desea eliminar este estudiante?\n"
                                   "También se borrarán sus inscripciones y notas."):
            return
        database.eliminar_estudiante(self.id_sel)
        self.limpiar()
        self.cargar()
