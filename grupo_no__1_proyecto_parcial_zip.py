# -*- coding: utf-8 -*-
"""Grupo_no_#1_Proyecto_Parcial.zip

Original file is located at
    https://colab.research.google.com/drive/1Eglw_LUShdkqs0HfjEFAJJSrHpGkrpn5
"""

# ==========================================
#   ETL - Limpieza de Calificaciones
#   Autor: Grupo #1
#   Proyecto: Universidad ABC - Grupo G1
#   Descripción:
#   Script para extraer, transformar y cargar (ETL)
#   un dataset de calificaciones con errores.
# ==========================================

import pandas as pd
from datetime import datetime
import os

# =============================
# FUNCIONES DEL PROCESO ETL
# =============================

def extraer_datos(ruta_input):
    """Carga el archivo CSV original."""
    if not os.path.exists(ruta_input):
        print(f"Error: No se encontró el archivo especificado: {ruta_input}")
        return None # Return None instead of exit()
    try:
        df = pd.read_csv(ruta_input, encoding='utf-8', sep=',')
        print(f"Archivo cargado correctamente. Total de registros: {len(df)}")
        return df
    except Exception as e:
        print(f"Error al leer el archivo: {e}")
        return None # Return None instead of exit()


def transformar_datos(df):
    """Limpieza y normalización del dataset."""
    print("Iniciando limpieza y normalización de datos...")

    # Eliminar columnas vacías
    df = df.dropna(axis=1, how='all')

    # Eliminar duplicados
    df = df.drop_duplicates()

    # Quitar espacios en blanco de nombres de columnas
    df.columns = df.columns.str.strip()

    # Normalizar nombres de columnas a minúsculas
    df.columns = [col.lower().replace(" ", "_") for col in df.columns]

    # Eliminar espacios en blanco en texto
    df = df.map(lambda x: x.strip() if isinstance(x, str) else x) # Changed from applymap to map

    # Rellenar valores vacíos en columnas numéricas con 0
    for col in df.select_dtypes(include=['int64', 'float64']):
        df[col] = df[col].fillna(0)

    # Rellenar valores vacíos en texto con "No especificado"
    for col in df.select_dtypes(include=['object']):
        df[col] = df[col].fillna("No especificado")

    # Asegurar que las calificaciones estén entre 0 y 100
    if 'calificacion' in df.columns:
        df['calificacion'] = df['calificacion'].apply(
            lambda x: 0 if x < 0 else (100 if x > 100 else x)
        )

    print("Limpieza completada correctamente.")
    return df


def cargar_datos(df, ruta_output):
    """Guarda el dataset limpio en un nuevo archivo CSV."""
    try:
        df.to_csv(ruta_output, index=False, encoding='utf-8')
        print(f"Archivo limpio guardado como: {ruta_output}")
    except Exception as e:
        print(f"Error al guardar el archivo limpio: {e}")
        # exit() # Removed exit()


def registrar_log(mensaje):
    """Guarda logs de ejecución en un archivo de texto."""
    with open("etl_log.txt", "a", encoding='utf-8') as f:
        f.write(f"[{datetime.now()}] {mensaje}\n")


# =============================
# PROGRAMA PRINCIPAL
# =============================

if __name__ == "__main__":
    # -----------------------------
    # Cambia estas rutas a donde tengas tu CSV
    # -----------------------------
    ruta_input = "/content/dataset_calificaciones_real (4).csv"
    ruta_output = "/content/dataset_limpio.csv" # Changed to a valid Colab path

    registrar_log("Inicio del proceso ETL")

    df = extraer_datos(ruta_input)

    if df is not None: # Add check for None
        df_limpio = transformar_datos(df)
        cargar_datos(df_limpio, ruta_output)
        registrar_log("Ejecución completada con éxito")
        print("Proceso ETL finalizado correctamente.")
    else:
        registrar_log("Proceso ETL fallido debido a error de extracción de datos.")
        print("Proceso ETL no completado debido a errores en la extracción de datos.")

using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Globalization;

class GradeRecord
{
    public string StudentId { get; set; }
    public string Nombre { get; set; }
    public string Apellido { get; set; }
    public string Materia { get; set; }
    public string Periodo { get; set; }
    public double Calificacion { get; set; }
    public double PromedioEstudiante { get; set; }
    public string Raw { get; set; }

    public override string ToString()
    {
        return $"{StudentId} | {Nombre} {Apellido} | {Materia} | {Periodo} | {Calificacion}";
    }

    public string ToCsv()
    {
        // reproducir columnas principales - ajustar si el CSV limpio cambia
        return string.Join(",", new string[] {
            StudentId,
            Nombre,
            Apellido,
            Materia,
            Periodo,
            Calificacion.ToString("0.##", CultureInfo.InvariantCulture)
        });
    }
}

class Logger
{
    private static string path = "app_log.txt";
    public static void Log(string level, string message)
    {
        var line = $"{DateTime.Now:yyyy-MM-dd HH:mm:ss} {level}: {message}";
        File.AppendAllText(path, line + Environment.NewLine);
    }
}

class Program
{
    static List<GradeRecord> db = new List<GradeRecord>();
    static string csvPath = "datos/dataset_limpio.csv";

    static void Main(string[] args)
    {
        Console.OutputEncoding = System.Text.Encoding.UTF8;
        Logger.Log("INFO", "Aplicación iniciada.");
        LoadCsv();
        Menu();
    }

    static void LoadCsv()
    {
        if (!File.Exists(csvPath))
        {
            Logger.Log("WARNING", $"CSV no encontrado en {csvPath}");
            Console.WriteLine($"CSV no encontrado en {csvPath}. Coloca el archivo limpio antes de continuar.");
            return;
        }
        var lines = File.ReadAllLines(csvPath);
        db.Clear();
        // suponer primera línea header
        for (int i = 1; i < lines.Length; i++)
        {
            var line = lines[i].Trim();
            if (string.IsNullOrEmpty(line)) continue;
            var parts = SplitSimpleCsv(line);
            if (parts.Length < 6) continue;
            double cal = 0;
            double.TryParse(parts[5], NumberStyles.Any, CultureInfo.InvariantCulture, out cal);
            db.Add(new GradeRecord {
                StudentId = parts[0].Trim(),
                Nombre = parts[1].Trim(),
                Apellido = parts[2].Trim(),
                Materia = parts[3].Trim(),
                Periodo = parts[4].Trim(),
                Calificacion = cal,
                Raw = parts[5].Trim()
            });
        }
        // calcular promedio por estudiante
        var proms = db.GroupBy(x=>x.StudentId)
                      .ToDictionary(g=>g.Key, g => g.Average(x=>x.Calificacion));
        foreach (var r in db) if (proms.ContainsKey(r.StudentId)) r.PromedioEstudiante = Math.Round(proms[r.StudentId],2);
        Logger.Log("INFO", $"CSV cargado. Registros: {db.Count}");
    }

    static string[] SplitSimpleCsv(string line)
    {
        // Split simple por comas (asume no comas dentro de campos)
        return line.Split(',');
    }

    static void Menu()
    {
        while (true)
        {
            Console.WriteLine("\n--- Menú principal ---");
            Console.WriteLine("1) Mostrar todos los registros");
            Console.WriteLine("2) Buscar por student_id");
            Console.WriteLine("3) Agregar registro");
            Console.WriteLine("4) Actualizar registro");
            Console.WriteLine("5) Eliminar registro");
            Console.WriteLine("6) Guardar cambios en CSV");
            Console.WriteLine("7) Comparar periodos para un estudiante");
            Console.WriteLine("0) Salir");
            Console.Write("Opción: ");
            var opt = Console.ReadLine();
            switch (opt)
            {
                case "1": ShowAll(); break;
                case "2": SearchById(); break;
                case "3": AddRecord(); break;
                case "4": UpdateRecord(); break;
                case "5": DeleteRecord(); break;
                case "6": SaveCsv(); break;
                case "7": ComparePeriods(); break;
                case "0": Logger.Log("INFO", "Aplicación finalizada por usuario."); return;
                default: Console.WriteLine("Opción inválida."); break;
            }
        }
    }

    static void ShowAll()
    {
        Console.WriteLine($"\nTotal registros: {db.Count}");
        foreach (var r in db)
        {
            Console.WriteLine(r.ToString());
        }
    }

    static void SearchById()
    {
        Console.Write("Student ID a buscar: ");
        var id = Console.ReadLine().Trim();
        var found = db.Where(x => x.StudentId == id).ToList();
        if (!found.Any()) { Console.WriteLine("No se encontraron registros."); Logger.Log("INFO", $"Búsqueda sin resultados para {id}"); return; }
        foreach (var r in found) Console.WriteLine(r.ToString());
        Logger.Log("INFO", $"Búsqueda realizada para {id}, resultados: {found.Count}");
    }

    static void AddRecord()
    {
        Console.WriteLine("Agregar nuevo registro:");
        var r = new GradeRecord();
        Console.Write("StudentId: "); r.StudentId = Console.ReadLine().Trim();
        Console.Write("Nombre: "); r.Nombre = Console.ReadLine().Trim();
        Console.Write("Apellido: "); r.Apellido = Console.ReadLine().Trim();
        Console.Write("Materia: "); r.Materia = Console.ReadLine().Trim();
        Console.Write("Periodo: "); r.Periodo = Console.ReadLine().Trim();
        Console.Write("Calificacion (num): ");
        if (!double.TryParse(Console.ReadLine(), NumberStyles.Any, CultureInfo.InvariantCulture, out double c)) c = 0;
        r.Calificacion = c;
        db.Add(r);
        Logger.Log("INFO", $"Registro agregado: {r.StudentId} {r.Materia} {r.Periodo}");
    }

    static void UpdateRecord()
    {
        Console.Write("StudentId del registro a actualizar: ");
        var id = Console.ReadLine().Trim();
        var recs = db.Where(x => x.StudentId == id).ToList();
        if (!recs.Any()) { Console.WriteLine("No hay registros con ese ID."); return; }
        Console.WriteLine("Selecciona índice:");
        for (int i = 0; i < recs.Count; i++) Console.WriteLine($"{i}) {recs[i].Materia} | {recs[i].Periodo} | {recs[i].Calificacion}");
        if (!int.TryParse(Console.ReadLine(), out int idx) || idx < 0 || idx >= recs.Count) { Console.WriteLine("Índice inválido."); return; }
        var r = recs[idx];
        Console.Write($"Nuevo nombre ({r.Nombre}): "); var v = Console.ReadLine(); if (!string.IsNullOrEmpty(v)) r.Nombre = v.Trim();
        Console.Write($"Nuevo apellido ({r.Apellido}): "); v = Console.ReadLine(); if (!string.IsNullOrEmpty(v)) r.Apellido = v.Trim();
        Console.Write($"Nueva materia ({r.Materia}): "); v = Console.ReadLine(); if (!string.IsNullOrEmpty(v)) r.Materia = v.Trim();
        Console.Write($"Nuevo periodo ({r.Periodo}): "); v = Console.ReadLine(); if (!string.IsNullOrEmpty(v)) r.Periodo = v.Trim();
        Console.Write($"Nueva calificacion ({r.Calificacion}): "); v = Console.ReadLine();
        if (double.TryParse(v, NumberStyles.Any, CultureInfo.InvariantCulture, out double nc)) r.Calificacion = nc;
        Logger.Log("INFO", $"Registro actualizado: {r.StudentId} {r.Materia} {r.Periodo}");
    }

    static void DeleteRecord()
    {
        Console.Write("StudentId del registro a eliminar: ");
        var id = Console.ReadLine().Trim();
        var recs = db.Where(x => x.StudentId == id).ToList();
        if (!recs.Any()) { Console.WriteLine("No hay registros con ese ID."); return; }
        Console.WriteLine("Selecciona índice para eliminar:");
        for (int i = 0; i < recs.Count; i++) Console.WriteLine($"{i}) {recs[i].Materia} | {recs[i].Periodo} | {recs[i].Calificacion}");
        if (!int.TryParse(Console.ReadLine(), out int idx) || idx < 0 || idx >= recs.Count) { Console.WriteLine("Índice inválido."); return; }
        var r = recs[idx];
        db.Remove(r);
        Logger.Log("WARNING", $"Registro eliminado: {r.StudentId} {r.Materia} {r.Periodo}");
    }

    static void SaveCsv()
    {
        try
        {
            var header = "student_id,nombre,apellido,materia,periodo,calificacion";
            var lines = new List<string> { header };
            foreach (var r in db) lines.Add(r.ToCsv());
            File.WriteAllLines(csvPath, lines);
            Logger.Log("INFO", $"CSV guardado: {csvPath}");
            Console.WriteLine("CSV guardado correctamente.");
        }
        catch (Exception ex)
        {
            Logger.Log("ERROR", "Error al guardar CSV: " + ex.Message);
            Console.WriteLine("Error al guardar CSV: " + ex.Message);
        }
    }

    static void ComparePeriods()
    {
        Console.Write("StudentId para comparar períodos: ");
        var id = Console.ReadLine().Trim();
        var recs = db.Where(x => x.StudentId == id).OrderBy(x => x.Periodo).ToList();
        if (!recs.Any()) { Console.WriteLine("No hay registros."); return; }
        var byMateria = recs.GroupBy(x => x.Materia);
        foreach (var g in byMateria)
        {
            var list = g.OrderBy(x => x.Periodo).ToList();
            if (list.Count >= 2)
            {
                var ini = list.First();
                var fin = list.Last();
                var delta = Math.Round(fin.Calificacion - ini.Calificacion,2);
                Console.WriteLine($"Materia: {g.Key} | {ini.Periodo}:{ini.Calificacion} -> {fin.Periodo}:{fin.Calificacion} | Δ = {delta}");
            }
            else
            {
                Console.WriteLine($"Materia: {g.Key} | No hay suficientes periodos para comparar.");
            }
        }
        Logger.Log("INFO", $"Comparación de periodos realizada para {id}");
    }
}
