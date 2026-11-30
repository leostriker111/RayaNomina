/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Transicion del modelo relacional a un modelo de DOCUMENTOS (MongoDB).
 *
 * En una base de documentos no hay JOIN barato: lo que se lee siempre junto se guarda
 * junto (incrustado) y lo que vive por su cuenta se guarda aparte (referencia). Reglas:
 *
 *   R1. Tabla DEPENDIENTE: su llave primaria contiene la llave foranea hacia su "padre" y
 *       ninguna otra tabla la referencia  ->  se INCRUSTA como arreglo dentro del padre.
 *       (recibo_concepto dentro de recibo: un renglon no existe sin su recibo)
 *   R2. Relacion 1:1 (la FK tambien es UNICA) y nadie mas referencia a la tabla hija
 *       ->  se INCRUSTA como subdocumento dentro del padre.
 *   R3. Cualquier otra llave foranea  ->  REFERENCIA (se guarda el id; se une con $lookup).
 *   R4. Relacion recursiva (una tabla que se apunta a si misma)  ->  siempre REFERENCIA.
 *   R5. Una llave primaria de una sola columna se vuelve el _id del documento.
 *
 * Los "conflictos" (casos donde la regla no es obvia) se explican al principio del script.
 */
package casemx;

import casemx.ModeloLogico.Columna;
import casemx.ModeloLogico.Foranea;
import casemx.ModeloLogico.Tabla;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class GeneradorNoSQL {

    private final ModeloLogico modelo;
    /** tabla hija -> (tabla padre, FK que las une, es arreglo) */
    private final Map<Tabla, Incrustacion> incrustadas = new LinkedHashMap<>();
    private final List<String> decisiones = new ArrayList<>();

    private static class Incrustacion {
        Tabla padre;
        Foranea fk;
        boolean arreglo;
    }

    public GeneradorNoSQL(ModeloLogico modelo) {
        this.modelo = modelo;
        decidir();
    }

    private int foraneasDe(String tabla) {
        Tabla t = modelo.tabla(tabla);
        return t == null ? 0 : t.foraneas.size();
    }

    private boolean alguienLaReferencia(Tabla t) {
        return modelo.tablas.stream().anyMatch(o -> o != t
                && o.foraneas.stream().anyMatch(f -> f.tablaDestino.equalsIgnoreCase(t.nombre)));
    }

    private void decidir() {
        for (Tabla t : modelo.tablas) {
            if (alguienLaReferencia(t)) {
                continue;
            }
            List<Foranea> enLlave = new ArrayList<>();
            for (Foranea f : t.foraneas) {
                boolean todasEnPk = f.columnas.stream().allMatch(c -> t.llavePrimaria.stream().anyMatch(p -> p.equalsIgnoreCase(c)));
                if (todasEnPk && !f.tablaDestino.equalsIgnoreCase(t.nombre)) {
                    enLlave.add(f);
                }
            }
            if (!enLlave.isEmpty()) {                                       // R1
                // N:M: se incrusta del lado "transaccional" (el que tiene mas llaves foraneas: recibo),
                // no del lado catalogo (concepto, que no apunta a nadie).
                enLlave.sort((x, y) -> Integer.compare(foraneasDe(y.tablaDestino), foraneasDe(x.tablaDestino)));
                Foranea f = enLlave.get(0);
                Incrustacion inc = new Incrustacion();
                inc.padre = modelo.tabla(f.tablaDestino);
                inc.fk = f;
                inc.arreglo = true;
                if (inc.padre != null) {
                    incrustadas.put(t, inc);
                    if (enLlave.size() > 1) {
                        decisiones.add("CONFLICTO N:M en " + t.nombre + ": une a " + f.tablaDestino + " con "
                                + enLlave.get(1).tablaDestino + ". Se incrusta en " + f.tablaDestino
                                + " (el lado con mas relaciones, el que 'es dueno' del dato; el otro es un catalogo) y del otro lado queda solo la referencia.");
                    } else {
                        decisiones.add(t.nombre + " no existe sin " + f.tablaDestino + ": se incrusta como arreglo (R1).");
                    }
                }
                continue;
            }
            for (Foranea f : t.foraneas) {                                  // R2
                boolean fkUnica = t.unicas.stream().anyMatch(u -> u.size() == f.columnas.size()
                        && u.stream().allMatch(c -> f.columnas.stream().anyMatch(x -> x.equalsIgnoreCase(c))));
                if (fkUnica && !f.tablaDestino.equalsIgnoreCase(t.nombre) && modelo.tabla(f.tablaDestino) != null) {
                    Incrustacion inc = new Incrustacion();
                    inc.padre = modelo.tabla(f.tablaDestino);
                    inc.fk = f;
                    inc.arreglo = false;
                    incrustadas.put(t, inc);
                    decisiones.add(t.nombre + " es 1:1 con " + f.tablaDestino + " y nadie mas la usa: se incrusta como subdocumento (R2).");
                    break;
                }
            }
        }
        for (Tabla t : modelo.tablas) {
            for (Foranea f : t.foraneas) {
                if (f.tablaDestino.equalsIgnoreCase(t.nombre)) {
                    decisiones.add(t.nombre + "." + String.join(",", f.columnas) + " es recursiva: se guarda como referencia (R4).");
                }
            }
            if (!incrustadas.containsKey(t) && alguienLaReferencia(t)) {
                long quienes = modelo.tablas.stream().filter(o -> o.foraneas.stream().anyMatch(f -> f.tablaDestino.equalsIgnoreCase(t.nombre))).count();
                if (quienes > 1) {
                    decisiones.add(t.nombre + " la usan " + quienes + " tablas: se queda como coleccion propia y las demas la referencian (R3).");
                }
            }
        }
    }

    public String generar() {
        List<String> s = new ArrayList<>();
        s.add("// ==========================================================================");
        s.add("// " + modelo.nombre + " · modelo de documentos para MongoDB");
        s.add("// Generado por brModelo (edicion CASE). Ejecutar en mongosh.");
        s.add("// ==========================================================================");
        s.add("//");
        s.add("// Decisiones de la transicion (relacional -> documentos):");
        decisiones.forEach(d -> s.add("//   * " + d));
        s.add("//");
        s.add("// Colecciones: " + String.join(", ", colecciones()));
        s.add("");
        for (Tabla t : modelo.tablas) {
            if (incrustadas.containsKey(t)) {
                continue;
            }
            s.add("db.createCollection(\"" + t.nombre + "\", {");
            s.add("  validator: { $jsonSchema: " + esquema(t, "  ") + " }");
            s.add("});");
            for (List<String> u : t.unicas) {
                s.add("db." + t.nombre + ".createIndex({ " + indice(u) + " }, { unique: true });");
            }
            for (Foranea f : t.foraneas) {
                if (!esLaIncrustacionDe(t, f)) {
                    s.add("db." + t.nombre + ".createIndex({ " + indice(f.columnas) + " });   // referencia a " + f.tablaDestino);
                }
            }
            s.add("");
        }
        s.add("// Ejemplo de consulta que en SQL seria un JOIN:");
        Tabla conRef = modelo.tablas.stream().filter(t -> !incrustadas.containsKey(t) && !t.foraneas.isEmpty()).findFirst().orElse(null);
        if (conRef != null) {
            Foranea f = conRef.foraneas.get(0);
            s.add("// db." + conRef.nombre + ".aggregate([{ $lookup: { from: \"" + f.tablaDestino + "\", localField: \""
                    + f.columnas.get(0) + "\", foreignField: \"" + campoDestino(f) + "\", as: \"" + f.tablaDestino + "\" } }])");
        }
        return String.join("\n", s);
    }

    private boolean esLaIncrustacionDe(Tabla hija, Foranea f) {
        Incrustacion i = incrustadas.get(hija);
        return i != null && i.fk == f;
    }

    private List<String> colecciones() {
        List<String> r = new ArrayList<>();
        modelo.tablas.stream().filter(t -> !incrustadas.containsKey(t)).forEach(t -> r.add(t.nombre));
        return r;
    }

    private String campoDestino(Foranea f) {
        Tabla d = modelo.tabla(f.tablaDestino);
        if (d != null && d.llavePrimaria.size() == 1 && !incrustadas.containsKey(d)) {
            return "_id";
        }
        return f.columnasDestino.get(0);
    }

    private String indice(List<String> cols) {
        List<String> r = new ArrayList<>();
        cols.forEach(c -> r.add(c + ": 1"));
        return String.join(", ", r);
    }

    private String esquema(Tabla t, String sangria) {
        List<String> props = new ArrayList<>();
        List<String> requeridos = new ArrayList<>();
        boolean pkSimple = t.llavePrimaria.size() == 1 && !incrustadas.containsKey(t);
        Incrustacion propia = incrustadas.get(t);
        for (Columna c : t.columnas) {
            // dentro del padre, la FK hacia el padre sobra: ya esta adentro
            if (propia != null && propia.fk.columnas.stream().anyMatch(x -> x.equalsIgnoreCase(c.nombre))) {
                continue;
            }
            String campo = (pkSimple && t.llavePrimaria.get(0).equalsIgnoreCase(c.nombre)) ? "_id" : c.nombre;
            props.add(sangria + "    " + campo + ": { bsonType: \"" + bson(c.tipo) + "\""
                    + (c.comentario.isEmpty() ? "" : ", description: " + Json.cadena(c.comentario)) + " }");
            if (!c.aceptaNulos()) {
                requeridos.add("\"" + campo + "\"");
            }
        }
        for (Map.Entry<Tabla, Incrustacion> e : incrustadas.entrySet()) {
            if (e.getValue().padre == t) {
                Tabla hija = e.getKey();
                String sub = esquema(hija, sangria + "    ");
                if (e.getValue().arreglo) {
                    props.add(sangria + "    " + hija.nombre + ": { bsonType: \"array\", items: " + sub + " }");
                } else {
                    props.add(sangria + "    " + hija.nombre + ": " + sub);
                }
            }
        }
        StringBuilder sb = new StringBuilder("{\n");
        sb.append(sangria).append("  bsonType: \"object\",\n");
        if (!requeridos.isEmpty()) {
            sb.append(sangria).append("  required: [").append(String.join(", ", requeridos)).append("],\n");
        }
        sb.append(sangria).append("  properties: {\n").append(String.join(",\n", props)).append('\n')
                .append(sangria).append("  }\n").append(sangria).append('}');
        return sb.toString();
    }

    static String bson(String tipo) {
        String t = tipo == null ? "" : tipo.toUpperCase();
        if (t.startsWith("BIGINT")) return "long";
        if (t.startsWith("INT") || t.startsWith("SMALLINT") || t.startsWith("SERIAL")) return "int";
        if (t.startsWith("NUMERIC") || t.startsWith("DECIMAL") || t.startsWith("NUMBER")) return "decimal";
        if (t.startsWith("REAL") || t.startsWith("FLOAT") || t.startsWith("DOUBLE")) return "double";
        if (t.startsWith("BOOL") || t.startsWith("BIT")) return "bool";
        if (t.startsWith("DATE") || t.startsWith("TIMESTAMP")) return "date";
        if (t.startsWith("JSON")) return "object";
        return "string";
    }
}
