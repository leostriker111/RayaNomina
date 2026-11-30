/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Revisa el modelo logico antes de generar codigo y explica cada problema con su arreglo.
 *   ERROR  = el script no correria o el modelo esta incompleto
 *   AVISO  = corre, pero hay algo que conviene revisar (nombres, posibles datos repetidos)
 */
package casemx;

import casemx.ModeloLogico.Columna;
import casemx.ModeloLogico.Foranea;
import casemx.ModeloLogico.Tabla;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class ValidadorModelo {

    public final List<String> errores = new ArrayList<>();
    public final List<String> avisos = new ArrayList<>();

    public ValidadorModelo(ModeloLogico m) {
        Map<String, Integer> vistos = new HashMap<>();
        for (Tabla t : m.tablas) {
            vistos.merge(t.nombre.toLowerCase(), 1, Integer::sum);
            if (t.llavePrimaria.isEmpty()) {
                errores.add(t.nombre + ": no tiene llave primaria. Marque la columna que identifica cada renglon como llave (PK).");
            }
            nombreValido("Tabla " + t.nombre, t.nombre);
            for (Columna c : t.columnas) {
                nombreValido("Columna " + t.nombre + "." + c.nombre, c.nombre);
                if (c.tipo.isEmpty()) {
                    errores.add(t.nombre + "." + c.nombre + ": no tiene tipo de dato. Use 'Editar tipos' en el menu Comandos.");
                }
            }
            for (Foranea f : t.foraneas) {
                Tabla d = m.tabla(f.tablaDestino);
                if (d == null || f.columnas.contains("?") || f.columnasDestino.contains("?")) {
                    errores.add(t.nombre + ": una llave foranea esta incompleta (no se sabe a que columna apunta).");
                    continue;
                }
                for (int i = 0; i < f.columnas.size(); i++) {
                    Columna local = t.columna(f.columnas.get(i));
                    Columna remota = d.columna(f.columnasDestino.get(i));
                    if (local != null && remota != null && !mismoTipo(local.tipo, remota.tipo)) {
                        errores.add(t.nombre + "." + local.nombre + " (" + local.tipo + ") apunta a " + d.nombre + "."
                                + remota.nombre + " (" + remota.tipo + "): los tipos deben ser iguales.");
                    }
                }
                boolean apuntaALlave = d.llavePrimaria.size() == f.columnasDestino.size()
                        && f.columnasDestino.stream().allMatch(x -> d.llavePrimaria.stream().anyMatch(p -> p.equalsIgnoreCase(x)));
                boolean apuntaAUnica = d.unicas.stream().anyMatch(u -> u.size() == f.columnasDestino.size()
                        && f.columnasDestino.stream().allMatch(x -> u.stream().anyMatch(p -> p.equalsIgnoreCase(x))));
                if (!apuntaALlave && !apuntaAUnica) {
                    errores.add(t.nombre + " -> " + d.nombre + ": la llave foranea debe apuntar a la llave primaria o a una columna UNICA.");
                }
            }
            boolean aislada = t.foraneas.isEmpty() && m.tablas.stream()
                    .noneMatch(o -> o.foraneas.stream().anyMatch(f -> f.tablaDestino.equalsIgnoreCase(t.nombre)));
            if (aislada && m.tablas.size() > 1) {
                avisos.add(t.nombre + ": no se relaciona con ninguna tabla. Esta bien si es un catalogo o una bitacora; si no, falta una relacion.");
            }
        }
        vistos.forEach((n, veces) -> {
            if (veces > 1) {
                errores.add("Hay " + veces + " tablas llamadas " + n + ".");
            }
        });
        posiblesRepetidos(m);
    }

    private void nombreValido(String que, String n) {
        if (!n.matches("[a-z_][a-z0-9_]*")) {
            avisos.add(que + ": use minusculas, numeros y guion bajo (sin acentos ni espacios) para que funcione igual en todos los manejadores.");
        }
        if (n.length() > 30) {
            avisos.add(que + ": tiene mas de 30 letras; Oracle antiguo y algunos reportes lo cortan.");
        }
    }

    private static boolean mismoTipo(String a, String b) {
        String x = a.toUpperCase().replace("INTEGER", "INT").replaceAll("\\s", "");
        String y = b.toUpperCase().replace("INTEGER", "INT").replaceAll("\\s", "");
        return x.equals(y) || (x.startsWith("INT") && y.startsWith("SERIAL")) || (y.startsWith("INT") && x.startsWith("SERIAL"));
    }

    /** La misma columna (que no es llave) en dos tablas puede ser un dato repetido (3FN). */
    private void posiblesRepetidos(ModeloLogico m) {
        Map<String, List<String>> donde = new HashMap<>();
        for (Tabla t : m.tablas) {
            for (Columna c : t.columnas) {
                if (c.esLlave || c.esForanea || c.nombre.startsWith("id_") || c.nombre.equals("nombre")
                        || c.nombre.equals("estado") || c.nombre.equals("tipo") || c.nombre.equals("activo")) {
                    continue;
                }
                donde.computeIfAbsent(c.nombre.toLowerCase(), k -> new ArrayList<>()).add(t.nombre);
            }
        }
        donde.forEach((col, tablas) -> {
            if (tablas.size() > 1) {
                avisos.add("La columna '" + col + "' esta en " + String.join(" y ", tablas)
                        + ". Si es el mismo dato, sobra en una (3FN); si es una COPIA DEL MOMENTO (por ejemplo el salario con el que se pago), esta bien y conviene documentarlo.");
            }
        });
    }

    public String reporte() {
        StringBuilder sb = new StringBuilder();
        sb.append("Revision del modelo logico\n==========================\n\n");
        if (errores.isEmpty() && avisos.isEmpty()) {
            return sb.append("Sin problemas: el modelo esta listo para generar codigo.\n").toString();
        }
        sb.append(errores.size()).append(" error(es), ").append(avisos.size()).append(" aviso(s)\n\n");
        errores.forEach(e -> sb.append("[ERROR] ").append(e).append('\n'));
        if (!errores.isEmpty()) {
            sb.append('\n');
        }
        avisos.forEach(a -> sb.append("[AVISO] ").append(a).append('\n'));
        return sb.toString();
    }

    public String aJson() {
        return "{\"errores\":" + Json.lista(errores) + ",\"avisos\":" + Json.lista(avisos) + "}";
    }
}
