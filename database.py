import hashlib
import os
import sqlite3
import unicodedata

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unifranz.db")
NOTA_APROBACION = 51


def normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or ""))
    return "".join(c for c in texto if unicodedata.category(c) != "Mn").lower()


def conectar():
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    con.create_function("norm", 1, normalizar)
    return con


def _hash(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _consultar(sql, params=()):
    con = conectar()
    try:
        return con.execute(sql, params).fetchall()
    finally:
        con.close()


def _ejecutar(sql, params=()):
    con = conectar()
    try:
        cur = con.execute(sql, params)
        con.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError as e:
        if "UNIQUE" in str(e):
            raise ValueError("Ya existe un registro con esos datos "
                             "(correo repetido o estudiante ya inscrito en la materia).")
        raise ValueError("No se pudo guardar: los datos no son válidos.")
    except sqlite3.Error as e:
        raise ValueError(f"Error de base de datos: {e}")
    finally:
        con.close()


def _requerido(valor, campo):
    valor = str(valor if valor is not None else "").strip()
    if not valor:
        raise ValueError(f"El campo '{campo}' no puede estar vacío.")
    return valor


def _validar_correo(correo):
    correo = _requerido(correo, "Correo")
    if "@" not in correo or "." not in correo.split("@")[-1]:
        raise ValueError("El correo no tiene un formato válido (ej: nombre@correo.com).")
    return correo.lower()


def _validar_carrera(id_carrera):
    if not id_carrera:
        raise ValueError("Debe seleccionar una carrera.")
    return int(id_carrera)


def validar_nota(nota):
    texto = _requerido(nota, "Nota").replace(",", ".")
    try:
        valor = float(texto)
    except ValueError:
        raise ValueError("La nota debe ser un número.")
    if not 0 <= valor <= 100:
        raise ValueError("La nota debe estar entre 0 y 100.")
    return valor


def crear_tablas():
    con = conectar()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT NOT NULL UNIQUE,
        contrasena TEXT NOT NULL,
        rol TEXT NOT NULL CHECK (rol IN ('administrador', 'docente'))
    );
    CREATE TABLE IF NOT EXISTS carreras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS estudiantes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellido TEXT NOT NULL,
        correo TEXT NOT NULL UNIQUE,
        id_carrera INTEGER NOT NULL,
        FOREIGN KEY (id_carrera) REFERENCES carreras(id)
    );
    CREATE TABLE IF NOT EXISTS materias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        semestre INTEGER NOT NULL CHECK (semestre BETWEEN 1 AND 10),
        id_carrera INTEGER NOT NULL,
        FOREIGN KEY (id_carrera) REFERENCES carreras(id)
    );
    CREATE TABLE IF NOT EXISTS inscripciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_estudiante INTEGER NOT NULL,
        id_materia INTEGER NOT NULL,
        nota REAL CHECK (nota IS NULL OR (nota >= 0 AND nota <= 100)),
        UNIQUE (id_estudiante, id_materia),
        FOREIGN KEY (id_estudiante) REFERENCES estudiantes(id) ON DELETE CASCADE,
        FOREIGN KEY (id_materia) REFERENCES materias(id) ON DELETE CASCADE
    );
    """)
    con.commit()
    con.close()
    _cargar_datos_iniciales()


def _cargar_datos_iniciales():
    if _consultar("SELECT COUNT(*) FROM usuarios")[0][0] > 0:
        return
    con = conectar()
    con.executemany("INSERT INTO usuarios (usuario, contrasena, rol) VALUES (?, ?, ?)", [
        ("admin", _hash("admin123"), "administrador"),
        ("docente", _hash("docente123"), "docente"),
    ])
    con.executemany("INSERT INTO carreras (nombre) VALUES (?)", [
        ("Ingeniería en Sistemas",), ("Administración de Empresas",),
        ("Derecho",), ("Psicología",), ("Contaduría Pública",),
    ])
    con.executemany("INSERT INTO estudiantes (nombre, apellido, correo, id_carrera) VALUES (?,?,?,?)", [
        ("Carlos", "Mamani", "carlos.mamani@unifranz.edu.bo", 1),
        ("Lucía", "Flores", "lucia.flores@unifranz.edu.bo", 1),
        ("Diego", "Rojas", "diego.rojas@unifranz.edu.bo", 1),
        ("Valeria", "Suárez", "valeria.suarez@unifranz.edu.bo", 2),
        ("Andrés", "Vargas", "andres.vargas@unifranz.edu.bo", 2),
        ("Camila", "Quiroga", "camila.quiroga@unifranz.edu.bo", 3),
        ("Marco", "Peña", "marco.pena@unifranz.edu.bo", 4),
        ("Daniela", "Cuéllar", "daniela.cuellar@unifranz.edu.bo", 5),
    ])
    con.executemany("INSERT INTO materias (nombre, semestre, id_carrera) VALUES (?,?,?)", [
        ("Álgebra I", 1, 1), ("Cálculo I", 1, 1), ("Introducción a la Programación", 1, 1),
        ("Física I", 2, 1), ("Programación 2", 2, 1), ("Base de Datos I", 3, 1),
        ("Contabilidad General", 1, 2), ("Matemática Financiera", 2, 2),
        ("Derecho Constitucional", 1, 3), ("Psicología General", 1, 4),
        ("Contabilidad Básica", 1, 5),
    ])
    con.executemany("INSERT INTO inscripciones (id_estudiante, id_materia, nota) VALUES (?,?,?)", [
        (1, 1, 78), (1, 2, 65), (1, 3, 90), (2, 1, 85), (2, 3, 72),
        (3, 1, 45), (3, 2, 58), (4, 7, 80), (5, 7, 55), (5, 8, None),
        (6, 9, 88), (7, 10, 92), (8, 11, 70),
    ])
    con.commit()
    con.close()


def validar_login(usuario, contrasena):
    usuario = _requerido(usuario, "Usuario")
    contrasena = _requerido(contrasena, "Contraseña")
    filas = _consultar(
        "SELECT id, usuario, rol FROM usuarios WHERE usuario = ? AND contrasena = ?",
        (usuario, _hash(contrasena)))
    return filas[0] if filas else None


def listar_carreras():
    return _consultar("SELECT id, nombre FROM carreras ORDER BY norm(nombre)")


def listar_estudiantes(filtro=""):
    like = f"%{normalizar(filtro).strip()}%"
    return _consultar("""
        SELECT e.id, e.nombre, e.apellido, e.correo, e.id_carrera, c.nombre
        FROM estudiantes e JOIN carreras c ON c.id = e.id_carrera
        WHERE norm(e.nombre) LIKE ? OR norm(e.apellido) LIKE ?
           OR norm(e.correo) LIKE ? OR norm(c.nombre) LIKE ?
        ORDER BY norm(e.apellido), norm(e.nombre)""", (like, like, like, like))


def obtener_estudiante(id_estudiante):
    filas = _consultar("""
        SELECT e.id, e.nombre, e.apellido, e.correo, e.id_carrera, c.nombre
        FROM estudiantes e JOIN carreras c ON c.id = e.id_carrera
        WHERE e.id = ?""", (id_estudiante,))
    return filas[0] if filas else None


def guardar_estudiante(nombre, apellido, correo, id_carrera):
    datos = (_requerido(nombre, "Nombre"), _requerido(apellido, "Apellido"),
             _validar_correo(correo), _validar_carrera(id_carrera))
    return _ejecutar("INSERT INTO estudiantes (nombre, apellido, correo, id_carrera) "
                     "VALUES (?, ?, ?, ?)", datos)


def modificar_estudiante(id_estudiante, nombre, apellido, correo, id_carrera):
    datos = (_requerido(nombre, "Nombre"), _requerido(apellido, "Apellido"),
             _validar_correo(correo), _validar_carrera(id_carrera), id_estudiante)
    _ejecutar("UPDATE estudiantes SET nombre=?, apellido=?, correo=?, id_carrera=? "
              "WHERE id=?", datos)


def eliminar_estudiante(id_estudiante):
    _ejecutar("DELETE FROM estudiantes WHERE id = ?", (id_estudiante,))


def listar_materias(filtro=""):
    like = f"%{normalizar(filtro).strip()}%"
    return _consultar("""
        SELECT m.id, m.nombre, m.semestre, m.id_carrera, c.nombre
        FROM materias m JOIN carreras c ON c.id = m.id_carrera
        WHERE norm(m.nombre) LIKE ? OR norm(c.nombre) LIKE ? OR CAST(m.semestre AS TEXT) = ?
        ORDER BY norm(c.nombre), m.semestre, norm(m.nombre)""", (like, like, filtro.strip()))


def _validar_semestre(semestre):
    texto = _requerido(semestre, "Semestre")
    if not texto.isdigit() or not 1 <= int(texto) <= 10:
        raise ValueError("El semestre debe ser un número entre 1 y 10.")
    return int(texto)


def guardar_materia(nombre, semestre, id_carrera):
    datos = (_requerido(nombre, "Nombre"), _validar_semestre(semestre),
             _validar_carrera(id_carrera))
    return _ejecutar("INSERT INTO materias (nombre, semestre, id_carrera) VALUES (?, ?, ?)", datos)


def modificar_materia(id_materia, nombre, semestre, id_carrera):
    datos = (_requerido(nombre, "Nombre"), _validar_semestre(semestre),
             _validar_carrera(id_carrera), id_materia)
    _ejecutar("UPDATE materias SET nombre=?, semestre=?, id_carrera=? WHERE id=?", datos)


def eliminar_materia(id_materia):
    _ejecutar("DELETE FROM materias WHERE id = ?", (id_materia,))


def listar_inscripciones(filtro=""):
    like = f"%{normalizar(filtro).strip()}%"
    return _consultar("""
        SELECT i.id, i.id_estudiante, e.apellido || ' ' || e.nombre,
               i.id_materia, m.nombre, i.nota
        FROM inscripciones i
        JOIN estudiantes e ON e.id = i.id_estudiante
        JOIN materias m ON m.id = i.id_materia
        WHERE norm(e.nombre) LIKE ? OR norm(e.apellido) LIKE ? OR norm(m.nombre) LIKE ?
        ORDER BY norm(e.apellido), norm(e.nombre), norm(m.nombre)""", (like, like, like))


def inscribir(id_estudiante, id_materia, nota=None):
    if not id_estudiante:
        raise ValueError("Debe seleccionar un estudiante.")
    if not id_materia:
        raise ValueError("Debe seleccionar una materia.")
    nota = validar_nota(nota) if str(nota if nota is not None else "").strip() else None
    return _ejecutar("INSERT INTO inscripciones (id_estudiante, id_materia, nota) "
                     "VALUES (?, ?, ?)", (id_estudiante, id_materia, nota))


def registrar_nota(id_inscripcion, nota):
    _ejecutar("UPDATE inscripciones SET nota = ? WHERE id = ?",
              (validar_nota(nota), id_inscripcion))


def eliminar_inscripcion(id_inscripcion):
    _ejecutar("DELETE FROM inscripciones WHERE id = ?", (id_inscripcion,))


def notas_de_estudiante(id_estudiante):
    return _consultar("""
        SELECT m.nombre, m.semestre, i.nota
        FROM inscripciones i JOIN materias m ON m.id = i.id_materia
        WHERE i.id_estudiante = ?
        ORDER BY m.semestre, norm(m.nombre)""", (id_estudiante,))


def totales():
    estudiantes = _consultar("SELECT COUNT(*) FROM estudiantes")[0][0]
    materias = _consultar("SELECT COUNT(*) FROM materias")[0][0]
    carreras = _consultar("SELECT COUNT(*) FROM carreras")[0][0]
    promedio = _consultar("SELECT AVG(nota) FROM inscripciones WHERE nota IS NOT NULL")[0][0]
    return {"estudiantes": estudiantes, "materias": materias, "carreras": carreras,
            "promedio": round(promedio, 1) if promedio is not None else 0}


if __name__ == "__main__":
    crear_tablas()
    print("Base de datos lista:", DB_PATH)
    print(totales())
