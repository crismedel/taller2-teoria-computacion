import tkinter as tk
from tkinter import filedialog, END, BOTH, RIGHT, LEFT, Y, SUNKEN, W, X
import tkinter.ttk as ttk

# Importamos la función principal de la lógica
try:
    from analizador_logica import analyze_java_file
except ImportError:
    print("Error: No se pudo encontrar el archivo 'analizador_logica.py'")
    print("Asegúrate de que 'analizador_logica.py' y 'main.py' estén en la misma carpeta.")
    exit()

# ==============================
#  INTERFAZ GRÁFICA (TKINTER + TABS)
# ==============================

def create_gui():
    root = tk.Tk()
    root.title("Analizador Sintáctico LL(1) para Subconjunto de Java")
    root.geometry("1000x700")

    # Frame superior con botones
    top_frame = tk.Frame(root)
    top_frame.pack(fill=X, padx=10, pady=10)

    label = tk.Label(top_frame, text="Archivo:")
    label.pack(side=LEFT, padx=(0, 5))
    
    file_label_text = tk.StringVar()
    file_label_text.set("Ningún archivo seleccionado")
    file_label = tk.Label(top_frame, textvariable=file_label_text, relief=SUNKEN, anchor=W, width=40)
    file_label.pack(side=LEFT, fill=X, expand=True, padx=5)

    browse_button = tk.Button(top_frame, text="Examinar...", width=15)
    browse_button.pack(side=LEFT, padx=5)
    
    # --- ¡NUEVO BOTÓN! ---
    clear_button = tk.Button(top_frame, text="Limpiar", width=10)
    clear_button.pack(side=LEFT, padx=5)

    # Notebook (pestañas)
    notebook = ttk.Notebook(root)
    notebook.pack(fill=BOTH, expand=True, padx=10, pady=(0, 10))

    # Helper para crear una pestaña con Text + Scrollbar
    def create_tab(title):
        frame = tk.Frame(notebook)
        text = tk.Text(frame, wrap="word", font=("Consolas", 10))
        text.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=text.yview)
        notebook.add(frame, text=title)
        return text

    text_summary = create_tab("Resumen")
    text_tokens = create_tab("Tokens")
    text_trace = create_tab("Trazas")
    text_grammar = create_tab("Gramática")
    text_first_follow = create_tab("FIRST/FOLLOW")
    text_table = create_tab("Tabla LL(1)")
    
    # --- ¡NUEVA PESTAÑA AÑADIDA! ---
    text_afd = create_tab("AFD Léxico")
    
    # Lista de todos los widgets de texto para limpiarlos
    # --- (Se añade text_afd a la lista) ---
    text_widgets = [text_summary, text_tokens, text_trace,
                    text_grammar, text_first_follow, text_table, text_afd]

    def seleccionar_archivo():
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo Java",
            filetypes=[("Archivos Java", "*.java"), ("Todos los archivos", "*.*")]
        )
        if file_path:
            # Actualizar etiqueta
            file_label_text.set(file_path.split('/')[-1])
            
            # Analizar
            data = analyze_java_file(file_path)

            # Limpiar cada pestaña
            for widget in text_widgets:
                widget.delete(1.0, END)

            # Cargar contenido en cada pestaña
            text_summary.insert(END, data["summary"])
            text_tokens.insert(END, data["tokens"])
            text_trace.insert(END, data["trace"])
            text_grammar.insert(END, data["grammar"])
            text_first_follow.insert(END, data["first_follow"])
            text_table.insert(END, data["parse_table"])
            
            # --- ¡SE AÑADE EL AFD A LA NUEVA PESTAÑA! ---
            text_afd.insert(END, data["afd"])

            # Mostrar primero la pestaña de resumen
            notebook.select(text_summary.master)

    # --- ¡NUEVA FUNCIÓN! ---
    def limpiar_pantalla():
        file_label_text.set("Ningún archivo seleccionado")
        for widget in text_widgets:
            widget.delete(1.0, END)
        # Opcional: volver a la pestaña de resumen
        notebook.select(text_summary.master)
        text_summary.insert(END, "Pantalla limpiada. Seleccione un nuevo archivo.")


    browse_button.config(command=seleccionar_archivo)
    clear_button.config(command=limpiar_pantalla) # Conectar el botón

    root.mainloop()

# ==============================
#  PROGRAMA PRINCIPAL
# ==============================

if __name__ == "__main__":
    create_gui()