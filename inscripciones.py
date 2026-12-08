import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import database
from estilos import GRIS, OSCURO, FUENTE, FUENTE_NEGRITA, boton, titulo, crear_tabla


def generar_reporte_excel(ruta, estudiante, notas):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Notas"
    ws["A1"] = "UNIFRANZ - Reporte de notas"
    ws["A1"].font = Font(bold=True, size=14, color="F57C00")
    ws["A2"] = f"Estudiante: {estudiante[2]} {estudiante[1]}"
    ws["A3"] = f"Carrera: {estudiante[5]}    Correo: {estudiante[3]}"

    encabezado = ["Materia", "Semestre", "Nota", "Estado"]
    ws.append([])
    ws.append(encabezado)
    for celda in ws[5]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor="F57C00")

    valores = []
    for materia, semestre, nota in notas:
        if nota is None:
            estado = "Sin nota"
        else:
            estado = "Aprobado" if nota >= database.NOTA_APROBACION else "Reprobado"
            valores.append(nota)
        ws.append([materia, semestre, nota, estado])

    promedio = round(sum(valores) / len(valores), 1) if valores else "-"
    ws.append([])
    ws.append(["Promedio", "", promedio])
    ws.cell(row=ws.max_row, column=1).font = Font(bold=True)
    ws.cell(row=ws.max_row, column=3).font = Font(bold=True)

    for col, ancho in zip("ABCD", (38, 10, 10, 12)):
        ws.column_dimensions[col].width = ancho
    wb.save(ruta)


class ModuloInscripciones(tk.Frame):
    def __init__(self, master, rol):
        super().__init__(master, bg=GRIS)
        self.es_admin = (rol == "administrador")
        self.id_sel = None
        self.filas = {}

        estudiantes = database.listar_estudiantes()
        materias = database.listar_materias()
        self.mapa_est = {f"{e[0]} - {e[2]} {e[1]}": e[0] for e in estudiantes}
        self.mapa_mat = {f"{m[0]} - {m[1]} ({m[4]})": m[0] for m in materias}
        self.est_por_id = {v: k for k, v in self.mapa_est.items()}
        self.mat_por_id = {v: k for k, v in self.mapa_mat.items()}

        titulo(self, "Inscripciones y notas").pack(anchor="w")

        self.var_est = tk.StringVar()
        self.var_mat = tk.StringVar()
        self.var_nota = tk.StringVar()
        form = tk.LabelFrame(self, text=" Inscripción / nota ", bg=GRIS, font=FUENTE_NEGRITA,
                             fg=OSCURO, padx=10, pady=8)
        form.pack(fill="x", pady=8)
        estado_combo = "readonly" if self.es_admin else "disabled"
        tk.Label(form, text="Estudiante", bg=GRIS, font=FUENTE).grid(row=0, column=0, sticky="e", padx=5, pady=4)
        ttk.Combobox(form, textvariable=self.var_est, values=list(self.mapa_est),
                     state=estado_combo, width=38).grid(row=0, column=1, padx=5)
        tk.Label(form, text="Materia", bg=GRIS, font=FUENTE).grid(row=1, column=0, sticky="e", padx=5, pady=4)
        ttk.Combobox(form, textvariable=self.var_mat, values=list(self.mapa_mat),
                     state=estado_combo, width=38).grid(row=1, column=1, padx=5)
        tk.Label(form, text="Nota (0-100)", bg=GRIS, font=FUENTE).grid(row=0, column=2, sticky="e", padx=5)
        tk.Entry(form, textvariable=self.var_nota, font=FUENTE, width=10).grid(row=0, column=3, sticky="w", padx=5)

        botones = tk.Frame(form, bg=GRIS)
        botones.grid(row=2, column=0, columnspan=4, pady=(8, 0))
        solo_admin = tk.NORMAL if self.es_admin else tk.DISABLED
        boton(botones, "Inscribir", self.inscribir, estado=solo_admin).pack(side="left", padx=4)
        boton(botones, "Guardar nota", self.guardar_nota, color=OSCURO).pack(side="left", padx=4)
        boton(botones, "Quitar inscripción", self.eliminar, color="#7A7A7A", estado=solo_admin).pack(side="left", padx=4)
        boton(botones, "Limpiar", self.limpiar, color="#7A7A7A").pack(side="left", padx=4)
        boton(botones, "Reporte Excel", self.reporte, color="#1D6F42").pack(side="left", padx=4)

        buscador = tk.Frame(self, bg=GRIS)
        buscador.pack(fill="x", pady=(6, 0))
        tk.Label(buscador, text="Buscar:", bg=GRIS, font=FUENTE_NEGRITA).pack(side="left")
        self.var_buscar = tk.StringVar()
        entrada = tk.Entry(buscador, textvariable=self.var_buscar, font=FUENTE, width=40)
        entrada.pack(side="left", padx=8)
        entrada.bind("<KeyRelease>", lambda e: self.cargar())

        self.tabla = crear_tabla(self, [("id", "ID", 50), ("estudiante", "Estudiante", 220),
                                        ("materia", "Materia", 260), ("nota", "Nota", 80)])
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar)
        self.cargar()

    def cargar(self):
        self.tabla.delete(*self.tabla.get_children())
        self.filas = {}
        for f in database.listar_inscripciones(self.var_buscar.get()):
            self.filas[str(f[0])] = f
            nota = "-" if f[5] is None else f"{f[5]:g}"
            self.tabla.insert("", "end", iid=str(f[0]), values=(f[0], f[2], f[4], nota))

    def seleccionar(self, event=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        f = self.filas[seleccion[0]]
        self.id_sel = f[0]
        self.var_est.set(self.est_por_id.get(f[1], ""))
        self.var_mat.set(self.mat_por_id.get(f[3], ""))
        self.var_nota.set("" if f[5] is None else f"{f[5]:g}")

    def limpiar(self):
        self.id_sel = None
        for var in (self.var_est, self.var_mat, self.var_nota):
            var.set("")
        self.tabla.selection_remove(self.tabla.selection())

    def inscribir(self):
        try:
            database.inscribir(self.mapa_est.get(self.var_est.get()),
                               self.mapa_mat.get(self.var_mat.get()), self.var_nota.get())
        except ValueError as e:
            messagebox.showwarning("Validación", str(e))
            return
        messagebox.showinfo("Éxito", "Inscripción registrada correctamente.")
        self.limpiar()
        self.cargar()

    def guardar_nota(self):
        if self.id_sel is None:
            messagebox.showwarning("Atención", "Seleccione una inscripción de la tabla.")
            return
        try:
            database.registrar_nota(self.id_sel, self.var_nota.get())
        except ValueError as e:
            messagebox.showwarning("Validación", str(e))
            return
        messagebox.showinfo("Éxito", "Nota guardada correctamente.")
        self.limpiar()
        self.cargar()

    def eliminar(self):
        if self.id_sel is None:
            messagebox.showwarning("Atención", "Seleccione una inscripción de la tabla.")
            return
        if not messagebox.askyesno("Confirmar eliminación", "¿Seguro que desea quitar esta inscripción?"):
            return
        database.eliminar_inscripcion(self.id_sel)
        self.limpiar()
        self.cargar()

    def reporte(self):
        id_est = self.mapa_est.get(self.var_est.get())
        if not id_est:
            messagebox.showwarning("Atención", "Seleccione un estudiante (o una fila de la tabla).")
            return
        estudiante = database.obtener_estudiante(id_est)
        notas = database.notas_de_estudiante(id_est)
        if not notas:
            messagebox.showinfo("Sin datos", "Este estudiante no tiene inscripciones.")
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")],
            initialfile=f"reporte_{estudiante[2]}_{estudiante[1]}.xlsx")
        if not ruta:
            return
        try:
            generar_reporte_excel(ruta, estudiante, notas)
        except ImportError:
            messagebox.showerror("Falta una librería",
                                 "Instale openpyxl para exportar a Excel:\n\npip install openpyxl")
            return
        except OSError:
            messagebox.showerror("No se pudo guardar",
                                 "No se pudo escribir el archivo. Si está abierto en Excel, "
                                 "ciérrelo o elija otro nombre o carpeta.")
            return
        messagebox.showinfo("Éxito", f"Reporte guardado en:\n{ruta}")
