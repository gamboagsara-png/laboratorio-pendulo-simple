"""
Laboratorio Virtual de Péndulo Simple.

Aplicación de consola modular para registrar mediciones experimentales de un
péndulo simple (longitud L y periodo T), tabular los datos y calcular la
aceleración de la gravedad (g) junto con su desviación estándar muestral e
incertidumbre estándar de la media.
"""

import csv
import math
import statistics

# Nombre del archivo CSV utilizado para guardar y cargar mediciones
ARCHIVO_CSV = "datos_pendulo.csv"

# Lista global que almacena las mediciones como tuplas (L, T),
# donde L es la longitud en metros (float > 0) y T es el periodo en segundos (float > 0).
mediciones: list[tuple[float, float]] = []


# ==============================================================================
# Funciones auxiliares de validación y cálculo
# ==============================================================================

def parsear_float_positivo(texto: str) -> float:
    """Convierte un texto a float finito estrictamente positivo.

    Lanza ValueError con un mensaje descriptivo si el texto no representa un
    número válido o si es menor o igual a cero.
    """
    try:
        valor = float(texto.strip())
    except ValueError as exc:
        raise ValueError("Debe ingresar un valor numérico válido (ejemplo: 1.25).") from exc

    # Se descartan valores no finitos (NaN, inf) y números menores o iguales a cero
    if not math.isfinite(valor) or valor <= 0:
        raise ValueError("El valor debe ser un número positivo mayor que cero.")

    return valor


def solicitar_float_positivo(mensaje: str) -> float:
    """Solicita al usuario un número real positivo y valida la entrada.

    Repite la solicitud hasta que el usuario ingrese un valor numérico finito
    estrictamente mayor que cero.
    """
    while True:
        entrada = input(mensaje)
        try:
            return parsear_float_positivo(entrada)
        except ValueError as error:
            print(f"Error: {error}")


def calcular_gravedad(longitud: float, periodo: float) -> float:
    """Calcula la aceleración de la gravedad g mediante g = (4 * pi^2 * L) / T^2."""
    return (4.0 * (math.pi ** 2) * longitud) / (periodo ** 2)


def obtener_gravedades(lista_mediciones: list[tuple[float, float]]) -> list[float]:
    """Devuelve una lista con el valor de g calculado para cada tupla (L, T)."""
    return [calcular_gravedad(longitud, periodo) for longitud, periodo in lista_mediciones]


def calcular_estadisticas_gravedad(valores_g: list[float]) -> tuple[float, float, float]:
    """Calcula media aritmética, desviación estándar muestral e incertidumbre estándar.

    Requiere al menos 2 valores para calcular la desviación estándar muestral.
    Retorna una tupla: (media, desviacion_estandar, incertidumbre_media).
    """
    media = statistics.mean(valores_g)
    desviacion_estandar = statistics.stdev(valores_g)
    incertidumbre = desviacion_estandar / math.sqrt(len(valores_g))
    return media, desviacion_estandar, incertidumbre


def ajustar_regresion_lineal(valores_x: list[float], valores_y: list[float]) -> tuple[float, float]:
    """Calcula pendiente m e intercepto b por mínimos cuadrados para y = m*x + b.

    Utiliza las sumatorias centradas para evitar errores numéricos y lanza
    ValueError si todos los valores de x son iguales (S_xx == 0).
    """
    media_x = statistics.mean(valores_x)
    media_y = statistics.mean(valores_y)

    s_xx = sum((x - media_x) ** 2 for x in valores_x)
    if s_xx < 1e-15:
        raise ValueError(
            "Todas las longitudes L son iguales; no es posible calcular la pendiente del ajuste."
        )

    s_xy = sum((x - media_x) * (y - media_y) for x, y in zip(valores_x, valores_y))
    pendiente = s_xy / s_xx
    intercepto = media_y - pendiente * media_x
    return pendiente, intercepto


# ==============================================================================
# Funciones correspondientes a las opciones del menú
# ==============================================================================

def agregar_medicion() -> None:
    """Opción 1: Solicita L y T positivos, y almacena la tupla (L, T) en mediciones."""
    print("\n--- Agregar nueva medición ---")
    longitud = solicitar_float_positivo("Ingrese la longitud L del péndulo (m): ")
    periodo = solicitar_float_positivo("Ingrese el periodo T de oscilación (s): ")

    mediciones.append((longitud, periodo))
    print(f"Medición #{len(mediciones)} registrada: L = {longitud:.4f} m, T = {periodo:.4f} s")


def mostrar_tabla_datos() -> None:
    """Opción 2: Imprime una tabla alineada con N°, L, T y g a 4 decimales."""
    print("\n--- Tabla de datos registrados ---")
    if not mediciones:
        print("No hay mediciones registradas todavía.")
        return

    encabezado = f"{'N°':>4} | {'L (m)':>12} | {'T (s)':>12} | {'g (m/s^2)':>14}"
    separador = "-" * len(encabezado)

    print(separador)
    print(encabezado)
    print(separador)

    for indice, (longitud, periodo) in enumerate(mediciones, start=1):
        gravedad = calcular_gravedad(longitud, periodo)
        print(f"{indice:>4} | {longitud:>12.4f} | {periodo:>12.4f} | {gravedad:>14.4f}")

    print(separador)


def calcular_g_promedio_e_incertidumbre() -> None:
    """Opción 3: Calcula g promedio, desviación estándar muestral e incertidumbre."""
    print("\n--- Cálculo de g promedio e incertidumbre ---")
    if len(mediciones) < 2:
        print(
            f"Se requieren al menos 2 mediciones para este cálculo "
            f"(actualmente hay {len(mediciones)})."
        )
        return

    valores_g = obtener_gravedades(mediciones)
    media, desviacion_estandar, incertidumbre = calcular_estadisticas_gravedad(valores_g)

    print(f"Total de mediciones analizadas: {len(valores_g)}")
    print(f"Resultado: g = {media:.4f} +/- {incertidumbre:.4f} m/s^2")
    print(f"Desviación estándar muestral: {desviacion_estandar:.4f} m/s^2")


def ajuste_lineal_t2_vs_l() -> None:
    """Opción 4: Realiza un ajuste lineal por mínimos cuadrados para T^2 = m*L + b."""
    print("\n--- Ajuste lineal T^2 vs L ---")
    if len(mediciones) < 2:
        print(
            f"Se requieren al menos 2 mediciones para el ajuste lineal "
            f"(actualmente hay {len(mediciones)})."
        )
        return

    longitudes = [longitud for longitud, _ in mediciones]
    periodos_cuadrado = [periodo ** 2 for _, periodo in mediciones]

    try:
        pendiente, intercepto = ajustar_regresion_lineal(longitudes, periodos_cuadrado)
    except ValueError as error:
        print(f"No se pudo realizar el ajuste lineal: {error}")
        return

    signo = "+" if intercepto >= 0 else "-"
    print(f"Ecuación ajustada: T^2 = {pendiente:.4f} * L {signo} {abs(intercepto):.4f}")

    # Si la pendiente es prácticamente cero, no es posible despejar g = 4*pi^2 / m
    if abs(pendiente) < 1e-9:
        print("No se puede estimar g porque la pendiente |m| es menor que 1e-9.")
        return

    g_ajuste = (4.0 * (math.pi ** 2)) / pendiente
    print(f"Valor estimado: g_ajuste = {g_ajuste:.4f} m/s^2")


def detectar_outliers() -> None:
    """Opción 5: Detecta mediciones atípicas cuyo puntaje |z| de g sea mayor que 2."""
    print("\n--- Detección de posibles outliers (|z| > 2) ---")
    if len(mediciones) < 3:
        print(
            f"Se requieren al menos 3 mediciones para detectar outliers "
            f"(actualmente hay {len(mediciones)})."
        )
        return

    valores_g = obtener_gravedades(mediciones)
    media, desviacion_estandar, _ = calcular_estadisticas_gravedad(valores_g)

    if desviacion_estandar == 0:
        print(
            "La desviación estándar es 0.0000 m/s^2 (todas las mediciones tienen el mismo g). "
            "No hay outliers."
        )
        return

    outliers: list[tuple[int, float, float, float, float]] = []
    for indice, ((longitud, periodo), gravedad) in enumerate(zip(mediciones, valores_g), start=1):
        puntaje_z = abs((gravedad - media) / desviacion_estandar)
        if puntaje_z > 2.0:
            outliers.append((indice, longitud, periodo, gravedad, puntaje_z))

    if not outliers:
        print("No se detectaron posibles outliers (ninguna medición tiene |z| > 2).")
        return

    encabezado = (
        f"{'N°':>4} | {'L (m)':>10} | {'T (s)':>10} | {'g (m/s^2)':>12} | {'|z|':>10}"
    )
    separador = "-" * len(encabezado)
    print(f"Se encontraron {len(outliers)} posible(s) outlier(s):")
    print(separador)
    print(encabezado)
    print(separador)
    for indice, longitud, periodo, gravedad, puntaje_z in outliers:
        print(
            f"{indice:>4} | {longitud:>10.4f} | {periodo:>10.4f} | "
            f"{gravedad:>12.4f} | {puntaje_z:>10.4f}"
        )
    print(separador)


def guardar_datos_csv() -> None:
    """Opción 6: Guarda las mediciones en datos_pendulo.csv con encabezados L_m y T_s."""
    print("\n--- Guardar datos en CSV ---")
    if not mediciones:
        print("No hay mediciones registradas para guardar.")
        return

    try:
        with open(ARCHIVO_CSV, mode="w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["L_m", "T_s"])
            for longitud, periodo in mediciones:
                escritor.writerow([longitud, periodo])
        print(f"Se guardaron {len(mediciones)} medición(es) correctamente en '{ARCHIVO_CSV}'.")
    except OSError as error:
        print(f"Error al guardar el archivo '{ARCHIVO_CSV}': {error}")


def cargar_datos_csv() -> None:
    """Opción 7: Lee datos_pendulo.csv, valida formato/datos y reemplaza mediciones."""
    print("\n--- Cargar datos desde CSV ---")
    nuevas_mediciones: list[tuple[float, float]] = []

    try:
        with open(ARCHIVO_CSV, mode="r", newline="", encoding="utf-8-sig") as archivo:
            lector = csv.reader(archivo)
            encabezado = next(lector, None)

            if encabezado is None:
                print(f"Error: El archivo '{ARCHIVO_CSV}' está vacío.")
                return

            encabezado_limpio = [columna.strip() for columna in encabezado]
            if encabezado_limpio != ["L_m", "T_s"]:
                print(
                    f"Error: Encabezados inválidos en '{ARCHIVO_CSV}'. "
                    f"Se esperaba ['L_m', 'T_s'] y se encontró {encabezado_limpio}."
                )
                return

            for num_fila, fila in enumerate(lector, start=2):
                # Ignora líneas completamente vacías al final o intermedias
                if not fila or all(celda.strip() == "" for celda in fila):
                    continue

                if len(fila) != 2:
                    raise ValueError(
                        f"Fila {num_fila}: se esperaban exactamente 2 columnas (L_m, T_s) "
                        f"y se encontraron {len(fila)}."
                    )

                try:
                    longitud = parsear_float_positivo(fila[0])
                    periodo = parsear_float_positivo(fila[1])
                except ValueError as error_valor:
                    raise ValueError(f"Fila {num_fila}: {error_valor}") from error_valor

                nuevas_mediciones.append((longitud, periodo))
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{ARCHIVO_CSV}'.")
        return
    except (csv.Error, ValueError, UnicodeDecodeError, OSError) as error:
        print(f"Error al leer '{ARCHIVO_CSV}': {error}")
        return

    if not nuevas_mediciones:
        print(
            f"Advertencia: '{ARCHIVO_CSV}' no contiene filas de mediciones válidas. "
            "La lista actual no fue modificada."
        )
        return

    # Reemplaza el contenido de la lista global manteniendo su referencia
    mediciones[:] = nuevas_mediciones
    print(f"Se cargaron {len(mediciones)} medición(es) desde '{ARCHIVO_CSV}'.")


def salir_programa() -> bool:
    """Opción 8: Finaliza la ejecución del laboratorio virtual."""
    print("\nSaliendo del Laboratorio Virtual de Péndulo Simple. ¡Hasta luego!")
    return False


# ==============================================================================
# Menú principal y punto de entrada
# ==============================================================================

def mostrar_menu() -> None:
    """Muestra en consola todas las opciones disponibles del laboratorio."""
    print("\n==============================================")
    print("   LABORATORIO VIRTUAL DE PÉNDULO SIMPLE")
    print("==============================================")
    print("1. Agregar medición (L, T)")
    print("2. Mostrar tabla de datos")
    print("3. Calcular g promedio e incertidumbre")
    print("4. Ajuste lineal T^2 vs L")
    print("5. Detectar posibles outliers")
    print("6. Guardar datos en CSV")
    print("7. Cargar datos desde CSV")
    print("8. Salir")
    print("==============================================")


def ejecutar_menu() -> None:
    """Ciclo principal del menú con despacho modular y validación de entrada."""
    # Mapeo de opciones numéricas a sus funciones correspondientes
    acciones = {
        1: agregar_medicion,
        2: mostrar_tabla_datos,
        3: calcular_g_promedio_e_incertidumbre,
        4: ajuste_lineal_t2_vs_l,
        5: detectar_outliers,
        6: guardar_datos_csv,
        7: cargar_datos_csv,
    }

    en_ejecucion = True
    while en_ejecucion:
        mostrar_menu()
        try:
            opcion = int(input("Seleccione una opción (1-8): ").strip())
        except ValueError:
            print("Error: Ingrese un número entero entre 1 y 8.")
            continue

        if opcion == 8:
            en_ejecucion = salir_programa()
        elif opcion in acciones:
            acciones[opcion]()
        else:
            print("Error: Opción fuera de rango. Seleccione un número del 1 al 8.")


if __name__ == "__main__":
    try:
        ejecutar_menu()
    except (KeyboardInterrupt, EOFError):
        print("\n\nPrograma interrumpido por el usuario. Finalizando...")
