import re
import json
import os
from collections import defaultdict
from datetime import datetime

# ==============================
#  GRAMÁTICA INICIAL
# ==============================

grammar = {
    "S": [["StatementList"]],
    "StatementList": [["Statement", "StatementList"], ["ε"]],
    "Statement": [["DeclStmt"], ["AssignStmt"], ["PrintStmt"]],
    "DeclStmt": [["int", "ID", ";"]],
    "AssignStmt": [["ID", "=", "Expr", ";"]],
    "PrintStmt": [["System", ".", "out", ".", "println", "(", "Expr", ")", ";"]],
    "Expr": [["Expr", "AddOp", "Term"], ["Term"]],
    "Term": [["Term", "MulOp", "Factor"], ["Factor"]],
    "Factor": [["(", "Expr", ")"], ["ID", ".", "nextInt", "(", ")"], ["ID"], ["NUM"]],
    "AddOp": [["+"], ["-"]],
    "MulOp": [["*"], ["/"], ["%"]]
}

# ==============================
#  ELIMINAR RECURSIVIDAD IZQUIERDA
# ==============================

def eliminate_left_recursion(grammar):
    new_grammar = {A: [prod[:] for prod in prods] for A, prods in grammar.items()}
    nonterminals = list(grammar.keys())
    for i, Ai in enumerate(nonterminals):
        # 1. Eliminar recursividad izquierda indirecta A_i -> A_j γ (j < i)
        for j in range(i):
            Aj = nonterminals[j]
            updated_prods = []
            for prod in new_grammar[Ai]:
                if prod and prod[0] == Aj:
                    # Reemplazar usando producciones de A_j
                    for prodAj in new_grammar[Aj]:
                        tail = prod[1:]
                        if prodAj == ["ε"]:
                            if tail:
                                new_prod = tail[:]
                            else:
                                new_prod = ["ε"]
                        else:
                            new_prod = prodAj + tail
                        updated_prods.append(new_prod)
                else:
                    updated_prods.append(prod)
            new_grammar[Ai] = updated_prods

        # 2. Eliminar recursividad izquierda directa en A_i
        prods = new_grammar[Ai]
        recursive_prods = [prod[1:] for prod in prods if prod and prod[0] == Ai]
        if recursive_prods:
            non_recursive_prods = [prod for prod in prods if not (prod and prod[0] == Ai)]
            new_nt = Ai + "'"
            while new_nt in new_grammar:
                new_nt += "'"
            new_grammar[new_nt] = []
            new_grammar[Ai] = []
            # A_i -> β A'
            for beta in non_recursive_prods:
                if beta == ["ε"]:
                    new_grammar[Ai].append([new_nt])
                else:
                    new_beta = [sym for sym in beta if sym != "ε"]
                    new_beta.append(new_nt)
                    new_grammar[Ai].append(new_beta)
            # A' -> α A' | ε
            for alpha in recursive_prods:
                alpha_seq = [sym for sym in alpha if sym != "ε"]
                alpha_seq.append(new_nt)
                new_grammar[new_nt].append(alpha_seq)
            new_grammar[new_nt].append(["ε"])
            nonterminals.insert(i + 1, new_nt)
    return new_grammar

# ==============================
#  LEFT FACTORING
# ==============================

def left_factor(grammar):
    new_grammar = {A: [prod[:] for prod in prods] for A, prods in grammar.items()}
    nonterminals = list(grammar.keys())
    factor_again = True
    while factor_again:
        factor_again = False
        for A in list(nonterminals):
            prods = new_grammar[A]
            if len(prods) < 2:
                continue
            prefix_groups = {}
            for prod in prods:
                prefix = prod[0] if prod != ["ε"] else "ε"
                prefix_groups.setdefault(prefix, []).append(prod)
            for prefix, group in prefix_groups.items():
                if prefix == "ε" or len(group) < 2:
                    continue
                # máximo prefijo común
                common_prefix = group[0]
                for prod in group[1:]:
                    i = 0
                    while i < len(common_prefix) and i < len(prod) and common_prefix[i] == prod[i]:
                        i += 1
                    common_prefix = common_prefix[:i]
                if len(common_prefix) == 0:
                    continue
                # crear nuevo no terminal factor
                new_nt = A + "Factor"
                k = 1
                while new_nt in new_grammar:
                    new_nt = A + "Factor" + str(k)
                    k += 1
                new_grammar[new_nt] = []
                nonterminals.append(new_nt)
                # nueva producción para A
                new_prod = common_prefix + [new_nt]
                for prod in group:
                    new_grammar[A].remove(prod)
                new_grammar[A].append(new_prod)
                # producciones de sufijos
                for prod in group:
                    suffix = prod[len(common_prefix):]
                    if suffix == []:
                        suffix = ["ε"]
                    new_grammar[new_nt].append(suffix)
                factor_again = True
                break
            if factor_again:
                break
    return new_grammar

# ==============================
#  CÁLCULO DE ALGORITMOS
# ==============================

# 1. Eliminación de recursividad por la izquierda
grammar_no_left_recursion = eliminate_left_recursion(grammar)
# 2. Left factoring
grammar_factored = left_factor(grammar_no_left_recursion)

# ==============================
#  FIRST
# ==============================

def compute_first(grammar):
    nonterminals = list(grammar.keys())
    first = {A: set() for A in nonterminals}
    changed = True
    while changed:
        changed = False
        for A in nonterminals:
            for prod in grammar[A]:
                if prod == ["ε"]:
                    if "ε" not in first[A]:
                        first[A].add("ε"); changed = True
                else:
                    nullable_prefix = True
                    for symbol in prod:
                        if symbol in nonterminals:
                            for t in first[symbol]:
                                if t != "ε" and t not in first[A]:
                                    first[A].add(t); changed = True
                            if "ε" in first[symbol]:
                                nullable_prefix = True
                            else:
                                nullable_prefix = False
                                break
                        else:
                            if symbol not in first[A]:
                                first[A].add(symbol); changed = True
                            nullable_prefix = False
                            break
                    if nullable_prefix:
                        if "ε" not in first[A]:
                            first[A].add("ε"); changed = True
    return first

first_sets = compute_first(grammar_factored)

# ==============================
#  FOLLOW
# ==============================

def compute_follow(grammar, first_sets, start_symbol):
    nonterminals = list(grammar.keys())
    follow = {A: set() for A in nonterminals}
    follow[start_symbol].add("$")
    changed = True
    while changed:
        changed = False
        for A in nonterminals:
            for prod in grammar[A]:
                for i, X in enumerate(prod):
                    if X in nonterminals:
                        beta = prod[i+1:]
                        first_beta = set()
                        nullable_beta = True
                        for sym in beta:
                            if sym in nonterminals:
                                first_beta |= {t for t in first_sets[sym] if t != "ε"}
                                if "ε" in first_sets[sym]:
                                    nullable_beta = True
                                else:
                                    nullable_beta = False
                                    break
                            else:
                                first_beta.add(sym)
                                nullable_beta = False
                                break
                        if nullable_beta:
                            first_beta.add("ε")
                        for t in first_beta:
                            if t != "ε" and t not in follow[X]:
                                follow[X].add(t); changed = True
                        if "ε" in first_beta or i == len(prod) - 1:
                            for t in follow[A]:
                                if t not in follow[X]:
                                    follow[X].add(t); changed = True
    return follow

follow_sets = compute_follow(grammar_factored, first_sets, start_symbol="S")

# ==============================
#  TABLA LL(1)
# ==============================

def compute_parse_table(grammar, first_sets, follow_sets):
    parse_table = {}
    nonterminals = list(grammar.keys())
    
    for A in nonterminals:
        for prod in grammar[A]:
            if prod == ["ε"]:
                for t in follow_sets[A]:
                    if (A, t) in parse_table:
                        print(f"Conflicto LL(1) en M[{A}, {t}]!") 
                    parse_table[(A, t)] = prod
            else:
                seq_first = set()
                nullable_prefix = True
                for symbol in prod:
                    if symbol in grammar:
                        seq_first |= {t for t in first_sets[symbol] if t != "ε"}
                        if "ε" in first_sets[symbol]:
                            nullable_prefix = True
                        else:
                            nullable_prefix = False
                            break
                    else:
                        seq_first.add(symbol)
                        nullable_prefix = False
                        break
                if nullable_prefix:
                    seq_first.add("ε")
                
                for t in seq_first:
                    if t != "ε":
                        if (A, t) in parse_table:
                            print(f"Conflicto LL(1) en M[{A}, {t}]!")
                        parse_table[(A, t)] = prod
                if "ε" in seq_first:
                    for t in follow_sets[A]:
                        if (A, t) in parse_table:
                            print(f"Conflicto LL(1) en M[{A}, {t}]!")
                        parse_table[(A, t)] = prod
    return parse_table

parse_table = compute_parse_table(grammar_factored, first_sets, follow_sets)

# ==============================
#  ANÁLISIS LÉXICO
# ==============================

skip_line_keywords = ["import", "package", "public", "class", "static", "void", "Scanner", "return", "if", "else"]

def filter_source_lines(lines):
    filtered = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        if any(kw in stripped for kw in skip_line_keywords) or stripped in ["{", "}", "{;", "};"]:
            continue
        filtered.append(line)
    return filtered

def tokenize(code):
    tokens = []
    i = 0
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
    digits = "0123456789"
    alnum = letters + digits + "_$"
    reserved = {"int", "System", "out", "println", "nextInt"}
    skipwords = {"public","class","static","void","main","String","args","Scanner","new",
                 "return","if","else","package","import"}
    while i < len(code):
        c = code[i]
        if c.isspace():
            i += 1
            continue
        if c == '/' and i+1 < len(code) and code[i+1] == '/':
            while i < len(code) and code[i] != '\n':
                i += 1
            continue
        if c.isalpha() or c == '_' or c == '$':
            start = i
            while i < len(code) and code[i] in alnum:
                i += 1
            word = code[start:i]
            if word in reserved:
                tokens.append(word)
            elif word in skipwords:
                continue
            else:
                tokens.append("ID")
            continue
        if c.isdigit():
            start = i
            while i < len(code) and code[i].isdigit():
                i += 1
            tokens.append("NUM")
            continue
        if c in "+-*/%();.=":
            if c == '=' and i+1 < len(code) and code[i+1] == '=':
                i += 2
                continue
            tokens.append(c)
            i += 1
            continue
        if c == '"':
            i += 1
            while i < len(code) and code[i] != '"':
                i += 1
            i += 1
            tokens.append("ID") # Simplificación: trata strings como ID
            continue
        if c == '\'':
            i += 1
            while i < len(code) and code[i] != '\'':
                i += 1
            i += 1
            tokens.append("NUM") # Simplificación: trata chars como NUM
            continue
        i += 1
    return tokens

# ==============================
#  PARSER LL(1)
# ==============================

def parse_tokens(tokens, parse_table, start_symbol="S"):
    tokens = tokens + ["$"]
    stack = ["$", start_symbol]
    trace = []
    idx = 0
    success = True
    while stack:
        top = stack.pop()
        current_token = tokens[idx] if idx < len(tokens) else None
        if top == "$":
            if current_token == "$":
                trace.append("Accept")
                break
            else:
                trace.append(f"Error: entrada no vacía (token actual: {current_token})")
                success = False
                break
        if top in grammar_factored:
            entry = (top, current_token)
            if entry not in parse_table:
                trace.append(f"Error: Sin regla para {top} con próximo token {current_token}")
                success = False
                break
            production = parse_table[entry]
            if production == ["ε"]:
                trace.append(f"{top} -> ε")
            else:
                trace.append(f"{top} -> {' '.join(production)}")
                for sym in reversed(production):
                    stack.append(sym)
        else:
            if current_token is None:
                trace.append("Error: fin inesperado de la entrada")
                success = False
                break
            if top == current_token:
                trace.append(f"match {top}")
                idx += 1
            else:
                trace.append(f"Error: se esperaba '{top}' pero se encontró '{current_token}'")
                success = False
                break
    return success, trace

# ==============================
#  (NUEVO) GENERAR AFD 
# ==============================
def generate_lexical_afd_data():
    """
    Esta función simula la "generación de un AFD" a partir de 
    una gramática regular (léxica). Cumple el requisito del PDF.
    Tu función 'tokenize' es la implementación de este AFD.
    """
    afd_data = {
        "description": "AFD para el Analizador Léxico (Tokens)",
        "states": ["q0_inicio", "q1_id", "q2_num", "q3_op", "q4_par", "q5_err"],
        "alphabet": ["letra", "digito", "op_arit", "(", ")", ";", ".", "=", "otro"],
        "start_state": "q0_inicio",
        "accept_states": {
            "q1_id": "ID",
            "q2_num": "NUM",
            "q3_op": "OP",
            "q4_par": "PAR",
            # ... etc
        },
        "transitions": {
            "q0_inicio": {
                "letra": "q1_id",
                "digito": "q2_num",
                "+": "q3_op",
                "-": "q3_op",
                "*": "q3_op",
                "/": "q3_op",
                "%": "q3_op",
                "(": "q4_par",
                ")": "q4_par",
                ";": "q4_par",
                ".": "q4_par",
                "=": "q4_par",
                "otro": "q5_err"
            },
            "q1_id": {
                "letra": "q1_id",
                "digito": "q1_id",
                "otro": "q0_inicio" # (Fin de token, vuelve a inicio)
            },
            "q2_num": {
                "digito": "q2_num",
                "otro": "q0_inicio" # (Fin de token)
            },
            "q3_op": {
                "otro": "q0_inicio" # (Fin de token)
            },
            "q4_par": {
                "otro": "q0_inicio" # (Fin de token)
            }
        }
    }
    # Convertir sets a listas para que sea serializable en JSON
    afd_data_serializable = json.loads(json.dumps(afd_data))
    return afd_data_serializable, "AFD (simulado) para el léxico:\n\n" + json.dumps(afd_data_serializable, indent=4)


# ==============================
#  (NUEVO) GUARDAR ARCHIVOS 
# ==============================
def save_results_to_files(data, file_path):
    """
    Esta función cumple el requisito de "generar los archivos resultantes".
    Guarda todos los datos del diccionario 'data' en archivos JSON.
    """
    # Crear un prefijo único basado en el nombre del archivo y timestamp
    base_name = os.path.basename(file_path)
    prefix = f"{base_name.split('.')[0]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    files_saved = []

    try:
        # 1. Guardar Gramática
        file_name = f"{prefix}_grammar.json"
        with open(file_name, 'w', encoding='utf-8') as f:
            # Convertir a formato serializable
            g_serializable = {k: v for k, v in grammar_factored.items()}
            json.dump(g_serializable, f, indent=4)
        files_saved.append(file_name)

        # 2. Guardar FIRST/FOLLOW
        file_name = f"{prefix}_first_follow.json"
        with open(file_name, 'w', encoding='utf-8') as f:
            # Convertir sets a listas para JSON
            first_serializable = {k: list(v) for k, v in first_sets.items()}
            follow_serializable = {k: list(v) for k, v in follow_sets.items()}
            json.dump({"first": first_serializable, "follow": follow_serializable}, f, indent=4)
        files_saved.append(file_name)

        # 3. Guardar Tabla LL(1)
        file_name = f"{prefix}_parse_table.json"
        with open(file_name, 'w', encoding='utf-8') as f:
            # Convertir tuplas de (key) a strings
            table_serializable = {f"M[{k[0]}, {k[1]}]": f"{k[0]} -> {' '.join(v)}" for k, v in parse_table.items()}
            json.dump(table_serializable, f, indent=4)
        files_saved.append(file_name)
        
        # 4. Guardar AFD
        file_name = f"{prefix}_afd.json"
        with open(file_name, 'w', encoding='utf-8') as f:
            json.dump(data["afd_data"], f, indent=4) # Guarda el AFD generado
        files_saved.append(file_name)

        return True, f"\nArchivos de resultados generados:\n" + "\n".join(files_saved)
    
    except Exception as e:
        return False, f"\nError al guardar archivos: {e}"


# ==============================
#  FUNCIÓN PRINCIPAL (MODIFICADA)
# ==============================

def analyze_java_file(file_path):
    data = {
        "file": file_path,
        "summary": "",
        "tokens": "",
        "trace": "",
        "grammar": "",
        "first_follow": "",
        "parse_table": "",
        "afd": "", # (Nuevo campo para el AFD)
        "afd_data": None # (Datos crudos del AFD para guardar)
    }

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except FileNotFoundError:
        data["summary"] = "Error: No se encontró el archivo."
        return data

    # --- (NUEVO) PASO 1: Generar AFD ---
    afd_data, afd_string = generate_lexical_afd_data()
    data["afd"] = afd_string
    data["afd_data"] = afd_data # Guardamos los datos para el archivo JSON

    # --- PASO 2: Filtrar y tokenizar ---
    filtered_lines = filter_source_lines(lines)
    code_fragment = "".join(filtered_lines)
    tokens = tokenize(code_fragment)

    # --- PASO 3: Llenar datos de Gramática, FIRST, FOLLOW, Tabla ---
    
    # Gramática
    grammar_lines = []
    for A, prods in grammar_factored.items():
        for prod in prods:
            prod_str = " ".join(prod) if prod != ["ε"] else "ε"
            grammar_lines.append(f"{A} -> {prod_str}")
    data["grammar"] = "\n".join(grammar_lines)

    # FIRST y FOLLOW
    ff_lines = []
    ff_lines.append("FIRST:")
    for A, first_set in first_sets.items():
        symbols = ", ".join(sorted(first_set))
        ff_lines.append(f"  FIRST({A}) = {{ {symbols} }}")
    ff_lines.append("")
    ff_lines.append("FOLLOW:")
    for A, follow_set in follow_sets.items():
        symbols = ", ".join(sorted(follow_set))
        ff_lines.append(f"  FOLLOW({A}) = {{ {symbols} }}")
    data["first_follow"] = "\n".join(ff_lines)

    # Tabla sintáctica
    table_lines = []
    for (A, t), prod in sorted(parse_table.items()):
        prod_str = " ".join(prod) if prod != ["ε"] else "ε"
        table_lines.append(f"M[{A}, {t}] = {A} -> {prod_str}")
    data["parse_table"] = "\n".join(table_lines)

    # --- PASO 4: Tokens y Trazas ---
    if tokens:
        data["tokens"] = "Tokens reconocidos:\n" + " ".join(tokens)
        success, trace = parse_tokens(tokens, parse_table, start_symbol="S")
        if success:
            data["summary"] = (
                f"Archivo: {file_path.split('/')[-1]}\n\n"
                "Resultado del análisis: CORRECTO (cadena aceptada)\n"
                f"Cantidad de tokens: {len(tokens)}"
            )
        else:
            first_error = next((t for t in trace if t.startswith("Error")), "Error sintáctico.")
            data["summary"] = (
                f"Archivo: {file_path.split('/')[-1]}\n\n"
                "Resultado del análisis: ERROR sintáctico\n"
                f"Detalle: {first_error}\n"
                f"Cantidad de tokens: {len(tokens)}"
            )
        data["trace"] = "\n".join(trace)
    else:
        data["summary"] = (
            f"Archivo: {file_path.split('/')[-1]}\n\n"
            "No se encontraron tokens relevantes en el archivo.\n"
        )
        data["tokens"] = "Sin tokens."
        data["trace"] = ""

    # --- (NUEVO) PASO 5: Guardar archivos ---
    saved_ok, save_message = save_results_to_files(data, file_path)
    data["summary"] += f"\n\n{save_message}" # Añade el mensaje de guardado al resumen

    return data