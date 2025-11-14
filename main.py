import time
import random
import sys

# --- Implementación de Algoritmos ---

def ordenamiento_burbuja(arr):
    """
    Algoritmo de Ordenamiento Burbuja.
    Complejidad Teórica:
    - Tiempo: O(n^2)
    - Espacio: O(1)
    """
    n = len(arr)
    # Creamos una copia para no modificar la lista original
    arr_copia = list(arr) 
    for i in range(n):
        intercambio = False
        for j in range(0, n-i-1):
            if arr_copia[j] > arr_copia[j+1]:
                arr_copia[j], arr_copia[j+1] = arr_copia[j+1], arr_copia[j]
                intercambio = True
        if not intercambio:
            break
    return arr_copia

def merge_sort(arr):
    """
    Algoritmo de Ordenamiento MergeSort.
    Complejidad Teórica:
    - Tiempo: O(n log n)
    - Espacio: O(n) (por los arreglos auxiliares)
    """
    # Creamos una copia para no modificar la lista original
    arr_copia = list(arr) 
    
    if len(arr_copia) > 1:
        mid = len(arr_copia) // 2
        L = arr_copia[:mid]
        R = arr_copia[mid:]

        merge_sort(L)
        merge_sort(R)

        i = j = k = 0
        while i < len(L) and j < len(R):
            if L[i] < R[j]:
                arr_copia[k] = L[i]
                i += 1
            else:
                arr_copia[k] = R[j]
                j += 1
            k += 1

        while i < len(L):
            arr_copia[k] = L[i]
            i += 1
            k += 1

        while j < len(R):
            arr_copia[k] = R[j]
            j += 1
            k += 1
    return arr_copia

def ordenamiento_nativo(arr):
    """
    Algoritmo de Ordenamiento nativo de Python (Timsort).
    Complejidad Teórica:
    - Tiempo: O(n log n)
    - Espacio: O(n) en el peor caso
    """
    arr_copia = list(arr)
    arr_copia.sort()
    return arr_copia

# --- Módulo de Pruebas (Evidencia Empírica) ---

def generar_lista_aleatoria(tamano):
    """Genera una lista de números aleatorios de un tamaño dado."""
    return [random.randint(0, 10000) for _ in range(tamano)]

def medir_tiempo(algoritmo, datos):
    """Mide el tiempo de ejecución de una función de ordenamiento."""
    # sys.getsizeof(datos) podría usarse para un análisis simple de espacio
    
    inicio = time.perf_counter() # Inicia el contador
    algoritmo(datos)             # Ejecuta el algoritmo
    fin = time.perf_counter()    # Detiene el contador
    
    return fin - inicio

def ejecutar_comparacion(tamanos_de_entrada):
    """
    Ejecuta la comparación para los algoritmos y tamaños de entrada dados.
    Esta es la función principal para la "Evidencia empírica"[cite: 245].
    """
    
    algoritmos = {
        "Burbuja (O(n^2))": ordenamiento_burbuja,
        "MergeSort (O(n log n))": merge_sort,
        "Nativo Python (Timsort)": ordenamiento_nativo
    }
    
    # Imprime la cabecera de la tabla de resultados
    print(f"{'Tamaño (N)':<12} | {'Burbuja':<20} | {'MergeSort':<20} | {'Nativo Python':<20}")
    print("-" * 78)

    # Ejecuta pruebas para cada tamaño
    for n in tamanos_de_entrada:
        datos = generar_lista_aleatoria(n)
        
        # Guardar tiempos
        tiempos = {}
        for nombre, func in algoritmos.items():
            tiempo_ejecucion = medir_tiempo(func, datos)
            tiempos[nombre] = tiempo_ejecucion
        
        # Imprime los resultados de esta iteración
        print(f"{n:<12} | {tiempos['Burbuja (O(n^2))']:<20.6f} | {tiempos['MergeSort (O(n log n))']:<20.6f} | {tiempos['Nativo Python (Timsort)']:<20.6f}")

# --- Ejecución Principal ---

if __name__ == "__main__":
    # Define los tamaños de 'n' para probar la escalabilidad
    # Empezamos con tamaños pequeños para Burbuja, ya que es muy lento
    tamanos = [100, 500, 1000, 2000, 5000] 
    
    print("Iniciando análisis de complejidad empírico...")
    print(f"Probando con tamaños: {tamanos}\n")
    
    ejecutar_comparacion(tamanos)
    
    print("\nAnálisis completado.")
    print("NOTA: Los tiempos están en segundos.")