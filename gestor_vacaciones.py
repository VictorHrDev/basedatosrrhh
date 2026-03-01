import sqlite3
import datetime

def crear_conexion_bd(db_file):
    """Crea una conexión a la base de datos SQLite."""
    conn = None
    try:
        conn = sqlite3.connect(db_file)
    except sqlite3.Error as e:
        print(e)
    return conn

def crear_tablas(conn):
    """Crea las tablas en la base de datos (versión simplificada para SQLite)."""
    cursor = conn.cursor()
    try:
        # Limpiar tablas existentes para una ejecución limpia cada vez
        cursor.execute("DROP TABLE IF EXISTS empleados")
        cursor.execute("DROP TABLE IF EXISTS HistorialLaboralInterno")
        cursor.execute("DROP TABLE IF EXISTS vacaciones_gozadas")

        # Crear tablas con sintaxis compatible con SQLite
        cursor.execute("""
        CREATE TABLE empleados (
            id INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL
        )
        """)
        cursor.execute("""
        CREATE TABLE HistorialLaboralInterno (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_empleado INTEGER,
            fecha_inicio TEXT,
            fecha_fin TEXT,
            cargo TEXT,
            FOREIGN KEY (id_empleado) REFERENCES empleados(id)
        )
        """)
        cursor.execute("""
        CREATE TABLE vacaciones_gozadas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_empleado INTEGER,
            fecha_inicio TEXT,
            dias_gozados INTEGER,
            FOREIGN KEY (id_empleado) REFERENCES empleados(id)
        )
        """)
        conn.commit()
    except sqlite3.Error as e:
        print(f"Error al crear tablas: {e}")


def insertar_datos_ejemplo(conn):
    """Inserta algunos datos de ejemplo para probar la lógica."""
    cursor = conn.cursor()
    try:
        # Insertar empleados
        cursor.execute("INSERT INTO empleados (id, nombre, apellido) VALUES (1, 'Juan', 'Perez')")
        cursor.execute("INSERT INTO empleados (id, nombre, apellido) VALUES (2, 'Maria', 'Gomez')")

        # Insertar historial laboral
        cursor.execute("INSERT INTO HistorialLaboralInterno (id_empleado, fecha_inicio, fecha_fin, cargo) VALUES (1, '2020-01-01', '2022-12-31', 'Desarrollador')")
        cursor.execute("INSERT INTO HistorialLaboralInterno (id_empleado, fecha_inicio, fecha_fin, cargo) VALUES (1, '2023-01-01', NULL, 'Desarrollador Senior')") # Empleado activo
        cursor.execute("INSERT INTO HistorialLaboralInterno (id_empleado, fecha_inicio, fecha_fin, cargo) VALUES (2, '2021-06-01', '2023-06-30', 'Analista de Datos')")

        # Insertar vacaciones gozadas
        cursor.execute("INSERT INTO vacaciones_gozadas (id_empleado, fecha_inicio, dias_gozados) VALUES (1, '2021-07-01', 10)")
        cursor.execute("INSERT INTO vacaciones_gozadas (id_empleado, fecha_inicio, dias_gozados) VALUES (2, '2022-08-15', 5)")

        conn.commit()
    except sqlite3.Error as e:
        print(f"Error al insertar datos de ejemplo: {e}")


def calcular_dias_trabajados(fecha_inicio, fecha_fin):
    """Calcula los días trabajados entre dos fechas."""
    if fecha_fin is None:
        fecha_fin = datetime.date.today()
    else:
        fecha_fin = datetime.datetime.strptime(fecha_fin, '%Y-%m-%d').date()
    
    fecha_inicio = datetime.datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
    return (fecha_fin - fecha_inicio).days

def calcular_vacaciones_acumuladas(conn, id_empleado):
    """Calcula los días de vacaciones acumulados para un empleado."""
    cursor = conn.cursor()
    cursor.execute("SELECT fecha_inicio, fecha_fin FROM HistorialLaboralInterno WHERE id_empleado = ?", (id_empleado,))
    historial = cursor.fetchall()

    dias_trabajados_totales = 0
    for fecha_inicio, fecha_fin in historial:
        dias_trabajados_totales += calcular_dias_trabajados(fecha_inicio, fecha_fin)
    
    # Lógica de cálculo de vacaciones (ejemplo: 15 días por cada 365 días trabajados)
    dias_vacaciones_acumulados = (dias_trabajados_totales / 365) * 15
    return dias_vacaciones_acumulados

def obtener_vacaciones_gozadas(conn, id_empleado):
    """Obtiene el total de días de vacaciones ya gozados por un empleado."""
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(dias_gozados) FROM vacaciones_gozadas WHERE id_empleado = ?", (id_empleado,))
    resultado = cursor.fetchone()[0]
    return resultado if resultado is not None else 0

def obtener_empleados(conn):
    """Obtiene la lista de todos los empleados."""
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, apellido FROM empleados")
    return cursor.fetchall()

def solicitar_vacaciones(conn, id_empleado, dias_solicitados):
    """Registra una nueva solicitud de vacaciones para un empleado."""
    cursor = conn.cursor()

    # Primero, verificar cuántos días pendientes tiene el empleado
    vacaciones_acumuladas = calcular_vacaciones_acumuladas(conn, id_empleado)
    vacaciones_gozadas = obtener_vacaciones_gozadas(conn, id_empleado)
    vacaciones_pendientes = vacaciones_acumuladas - vacaciones_gozadas

    if dias_solicitados > vacaciones_pendientes:
        print(f"\nError: El empleado {id_empleado} no tiene suficientes días de vacaciones pendientes.")
        print(f"Días pendientes: {vacaciones_pendientes:.2f}, Días solicitados: {dias_solicitados}")
        return False

    try:
        # Insertar la nueva solicitud de vacaciones
        fecha_solicitud = datetime.date.today().strftime('%Y-%m-%d')
        cursor.execute("INSERT INTO vacaciones_gozadas (id_empleado, fecha_inicio, dias_gozados) VALUES (?, ?, ?)",
                       (id_empleado, fecha_solicitud, dias_solicitados))
        conn.commit()
        print(f"\nSe han registrado {dias_solicitados} días de vacaciones para el empleado {id_empleado}.")
        return True
    except sqlite3.Error as e:
        print(f"Error al registrar la solicitud de vacaciones: {e}")
        return False

def mostrar_menu():
    """Muestra el menú principal de la aplicación."""
    print("\n--- Gestor de Vacaciones Interactivo ---")
    print("1. Ver balance de vacaciones de un empleado")
    print("2. Solicitar vacaciones para un empleado")
    print("3. Listar todos los empleados")
    print("4. Salir")
    return input("Seleccione una opción: ")

def main():
    db_file = 'rrhh.db'
    conn = crear_conexion_bd(db_file)

    if conn is not None:
        # Asegurarse de que las tablas y datos de ejemplo existan
        crear_tablas(conn)
        insertar_datos_ejemplo(conn)

        while True:
            opcion = mostrar_menu()

            if opcion == '1':
                print("\n--- Ver Balance de Vacaciones ---")
                id_empleado = input("Ingrese el ID del empleado: ")
                try:
                    id_empleado = int(id_empleado)
                    vacaciones_acumuladas = calcular_vacaciones_acumuladas(conn, id_empleado)
                    vacaciones_gozadas = obtener_vacaciones_gozadas(conn, id_empleado)
                    vacaciones_pendientes = vacaciones_acumuladas - vacaciones_gozadas
                    cursor = conn.cursor()
                    cursor.execute("SELECT nombre, apellido FROM empleados WHERE id = ?", (id_empleado,))
                    nombre, apellido = cursor.fetchone()
                    print(f"\n--- Empleado: {nombre} {apellido} ---")
                    print(f"Días de vacaciones pendientes: {vacaciones_pendientes:.2f}")
                except (ValueError, TypeError):
                    print("Error: ID de empleado no válido o no encontrado.")

            elif opcion == '2':
                print("\n--- Solicitar Vacaciones ---")
                id_empleado = input("Ingrese el ID del empleado: ")
                dias_solicitados = input("Ingrese la cantidad de días a solicitar: ")
                try:
                    id_empleado = int(id_empleado)
                    dias_solicitados = int(dias_solicitados)
                    solicitar_vacaciones(conn, id_empleado, dias_solicitados)
                except ValueError:
                    print("Error: El ID del empleado y los días deben ser números.")

            elif opcion == '3':
                print("\n--- Lista de Empleados ---")
                empleados = obtener_empleados(conn)
                for id_empleado, nombre, apellido in empleados:
                    print(f"ID: {id_empleado}, Nombre: {nombre} {apellido}")

            elif opcion == '4':
                print("Saliendo del programa.")
                break

            else:
                print("Opción no válida. Por favor, intente de nuevo.")

        conn.close()

if __name__ == '__main__':
    main()