/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Genera codigo de aplicacion a partir del modelo logico:
 *   - Python: una clase de datos por tabla + las consultas SQL como CADENAS con nombre
 *     (INSERTAR_x, BUSCAR_x, LISTAR_x, ACTUALIZAR_x, BORRAR_x), listas para psycopg.
 *   - Diccionario de datos en Markdown (tabla, columna, tipo, nulos, llaves, descripcion).
 */
package casemx;

import casemx.ModeloLogico.Columna;
import casemx.ModeloLogico.Foranea;
import casemx.ModeloLogico.Tabla;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

public class GeneradorCodigoApp {

    private final ModeloLogico modelo;

    public GeneradorCodigoApp(ModeloLogico modelo) {
        this.modelo = modelo;
    }

    // ================================================================== Python

    public String python() {
        List<String> s = new ArrayList<>();
        s.add("\"\"\"");
        s.add(modelo.nombre + " - clases de datos y consultas SQL.");
        s.add("Generado por brModelo (edicion CASE). Cada consulta es una cadena de texto con nombre:");
        s.add("se busca por su nombre (Ctrl+F) y se ejecuta con psycopg:");
        s.add("");
        s.add("    with conexion.cursor() as cur:");
        s.add("        cur.execute(BUSCAR_EMPLEADO, {\"id_empleado\": 7})");
        s.add("\"\"\"");
        s.add("from dataclasses import dataclass");
        s.add("from datetime import date, datetime");
        s.add("from decimal import Decimal");
        s.add("");
        for (Tabla t : modelo.ordenDeCreacion()) {
            s.add("");
            s.add("# " + "=".repeat(76));
            s.add("# " + t.nombre + (t.comentario.isEmpty() ? "" : ": " + t.comentario.replace("\n", " ")));
            s.add("# " + "=".repeat(76));
            s.add("");
            s.add("@dataclass");
            s.add("class " + clase(t.nombre) + ":");
            // primero las obligatorias (dataclass no deja poner opcionales antes)
            List<Columna> orden = new ArrayList<>();
            t.columnas.stream().filter(c -> !c.aceptaNulos()).forEach(orden::add);
            t.columnas.stream().filter(Columna::aceptaNulos).forEach(orden::add);
            for (Columna c : orden) {
                String linea = "    " + c.nombre + ": " + tipoPython(c.tipo) + (c.aceptaNulos() ? " | None = None" : "");
                if (!c.comentario.isEmpty()) {
                    linea += "    # " + c.comentario.replace("\n", " ");
                }
                s.add(linea);
            }
            s.add("");
            String may = t.nombre.toUpperCase();
            List<String> pk = t.llavePrimaria;
            String donde = pk.stream().map(p -> p + " = %(" + p + ")s").collect(Collectors.joining(" AND "));
            List<String> insertables = t.columnas.stream()
                    .filter(c -> !(pk.size() == 1 && pk.get(0).equalsIgnoreCase(c.nombre) && c.tipo.toUpperCase().startsWith("INT") && c.nombre.toLowerCase().startsWith("id")))
                    .map(c -> c.nombre).collect(Collectors.toList());
            s.add("INSERTAR_" + may + " = \"\"\"");
            s.add("    INSERT INTO " + t.nombre + " (" + String.join(", ", insertables) + ")");
            s.add("    VALUES (" + insertables.stream().map(c -> "%(" + c + ")s").collect(Collectors.joining(", ")) + ")");
            if (!pk.isEmpty()) {
                s.add("    RETURNING " + String.join(", ", pk));
            }
            s.add("\"\"\"");
            if (!pk.isEmpty()) {
                s.add("");
                s.add("BUSCAR_" + may + " = \"\"\"");
                s.add("    SELECT * FROM " + t.nombre + " WHERE " + donde);
                s.add("\"\"\"");
                List<String> cambiables = t.columnas.stream().filter(c -> pk.stream().noneMatch(p -> p.equalsIgnoreCase(c.nombre)))
                        .map(c -> "        " + c.nombre + " = %(" + c.nombre + ")s").collect(Collectors.toList());
                if (!cambiables.isEmpty()) {
                    s.add("");
                    s.add("ACTUALIZAR_" + may + " = \"\"\"");
                    s.add("    UPDATE " + t.nombre + " SET");
                    s.add(String.join(",\n", cambiables));
                    s.add("    WHERE " + donde);
                    s.add("\"\"\"");
                }
                s.add("");
                s.add("BORRAR_" + may + " = \"\"\"");
                s.add("    DELETE FROM " + t.nombre + " WHERE " + donde);
                s.add("\"\"\"");
            }
            s.add("");
            s.add("LISTAR_" + may + " = \"\"\"");
            s.add("    SELECT * FROM " + t.nombre + (pk.isEmpty() ? "" : " ORDER BY " + String.join(", ", pk)));
            s.add("\"\"\"");
            for (Foranea f : t.foraneas) {
                s.add("");
                s.add("# " + t.nombre + " con los datos de su " + f.tablaDestino + " (JOIN por la llave foranea)");
                s.add("LISTAR_" + may + "_CON_" + f.tablaDestino.toUpperCase() + "_POR_" + String.join("_", f.columnas).toUpperCase() + " = \"\"\"");
                StringBuilder on = new StringBuilder();
                for (int i = 0; i < f.columnas.size(); i++) {
                    if (i > 0) on.append(" AND ");
                    on.append("d.").append(f.columnasDestino.get(i)).append(" = t.").append(f.columnas.get(i));
                }
                s.add("    SELECT t.*, d.*");
                s.add("    FROM " + t.nombre + " t");
                s.add("    " + (f.columnas.stream().anyMatch(c -> t.columna(c) != null && t.columna(c).aceptaNulos()) ? "LEFT JOIN " : "JOIN ")
                        + f.tablaDestino + " d ON " + on);
                s.add("\"\"\"");
            }
        }
        return String.join("\n", s) + "\n";
    }

    private static String clase(String tabla) {
        StringBuilder sb = new StringBuilder();
        for (String p : tabla.split("_")) {
            if (!p.isEmpty()) {
                sb.append(Character.toUpperCase(p.charAt(0))).append(p.substring(1).toLowerCase());
            }
        }
        return sb.toString();
    }

    static String tipoPython(String tipo) {
        String t = tipo == null ? "" : tipo.toUpperCase();
        if (t.startsWith("INT") || t.startsWith("SMALLINT") || t.startsWith("BIGINT") || t.startsWith("SERIAL")) return "int";
        if (t.startsWith("NUMERIC") || t.startsWith("DECIMAL") || t.startsWith("NUMBER")) return "Decimal";
        if (t.startsWith("REAL") || t.startsWith("FLOAT") || t.startsWith("DOUBLE")) return "float";
        if (t.startsWith("BOOL")) return "bool";
        if (t.startsWith("TIMESTAMP") || t.startsWith("DATETIME")) return "datetime";
        if (t.startsWith("DATE")) return "date";
        if (t.startsWith("JSON")) return "dict";
        return "str";
    }

    // ============================================================= Diccionario

    public String diccionario() {
        List<String> s = new ArrayList<>();
        s.add("# Diccionario de datos: " + modelo.nombre);
        s.add("");
        s.add("Generado por brModelo (edicion CASE). " + modelo.tablas.size() + " tablas.");
        for (Tabla t : modelo.ordenDeCreacion()) {
            s.add("");
            s.add("## " + t.nombre);
            if (!t.comentario.isEmpty()) {
                s.add("");
                s.add(t.comentario);
            }
            s.add("");
            s.add("| Columna | Tipo | Nulos | Llave | Descripción |");
            s.add("|---|---|---|---|---|");
            for (Columna c : t.columnas) {
                List<String> llaves = new ArrayList<>();
                if (t.llavePrimaria.stream().anyMatch(p -> p.equalsIgnoreCase(c.nombre))) llaves.add("PK");
                for (Foranea f : t.foraneas) {
                    int i = indice(f.columnas, c.nombre);
                    if (i >= 0) llaves.add("FK → " + f.tablaDestino + "." + f.columnasDestino.get(i));
                }
                if (t.unicas.stream().anyMatch(u -> indice(u, c.nombre) >= 0)) llaves.add("UQ");
                String desc = c.comentario.replace("\n", " ");
                String extra = c.complemento.replaceAll("(?i)NOT NULL", "").trim();
                if (!extra.isEmpty()) desc = (desc + " `" + extra + "`").trim();
                s.add("| " + c.nombre + " | " + c.tipo + " | " + (c.aceptaNulos() ? "sí" : "no") + " | "
                        + String.join(", ", llaves) + " | " + desc.replace("|", "\\|") + " |");
            }
        }
        return String.join("\n", s) + "\n";
    }

    private static int indice(List<String> l, String n) {
        for (int i = 0; i < l.size(); i++) {
            if (l.get(i).equalsIgnoreCase(n)) return i;
        }
        return -1;
    }
}
