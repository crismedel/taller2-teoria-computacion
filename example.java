package com.ejemplo;

import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        // 1. Declaración de variables (DeclStmt)
        int numeroA;
        int numeroB;
        int resultado;
        int entrada;

        // 2. Asignación simple (AssignStmt)
        numeroA = 10;
        numeroB = 5;

        // 3. Asignaciones con Expresiones Aritméticas (Expr, Term, Factor)
        resultado = numeroA + numeroB * 2;
        
        // Prueba de paréntesis y precedencia
        resultado = (numeroA + numeroB) * 2;

        // 4. Simulación de entrada de datos (Scanner)
        entrada = sc.nextInt();

        // 5. Sentencia de Impresión (PrintStmt)
        System.out.println(resultado);
        
        // Impresión con expresión compleja
        System.out.println(entrada + 100);
    }
}