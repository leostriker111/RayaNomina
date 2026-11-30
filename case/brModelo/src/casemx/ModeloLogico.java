/*
 * brModelo - edicion CASE (Raya). GPL-3.0, igual que brModelo.
 *
 * Copia "plana" del diagrama logico: tablas, columnas y llaves en listas simples.
 * Todos los generadores (SQL, NoSQL, Python, diccionario) y el validador leen ESTO,
 * nunca el diagrama directamente. Asi cada generador es corto y no depende del dibujo.
 */
package casemx;

import diagramas.logico.Campo;
import diagramas.logico.Constraint;
import diagramas.logico.DiagramaLogico;
import diagramas.logico.Tabela;
import java.util.ArrayList;
import java.util.List;

public class ModeloLogico {

    public String nombre = "";
    public final List<Tabla> tablas = new ArrayList<>();

    public static class Columna {
        public String nombre;
        public String tipo;          // como lo escribio el usuario: INTEGER, VARCHAR(80), NUMERIC(10,2)...
        public String complemento;   // NOT NULL, DEFAULT ..., CHECK (...)
        public String comentario;    // el "diccionario" del campo en brModelo
        public boolean esLlave;
        public boolean esForanea;
        public boolean esUnica;

        public boolean aceptaNulos() {
            return !esLlave && !complemento.toUpperCase().contains("NOT NULL");
        }
    }

    public static class Foranea {
        public String nombre = "";
        public List<String> columnas = new ArrayList<>();     // en esta tabla
        public String tablaDestino;
        public List<String> columnasDestino = new ArrayList<>();
        public String alBorrar = "";
        public String alActualizar = "";
    }

    public static class Tabla {
        public String nombre;
        public String comentario = "";
        public List<Columna> columnas = new ArrayList<>();
        public List<String> llavePrimaria = new ArrayList<>();
        public String nombreLlavePrimaria = "";
        public List<List<String>> unicas = new ArrayList<>();
        public List<Foranea> foraneas = new ArrayList<>();

        public Columna columna(String n) {
            return columnas.stream().filter(c -> c.nombre.equalsIgnoreCase(n)).findFirst().orElse(null);
        }
    }

    public Tabla tabla(String n) {
        return tablas.stream().filter(t -> t.nombre.equalsIgnoreCase(n)).findFirst().orElse(null);
    }

    /** Lee el diagrama logico abierto y regresa su copia plana. */
    public static ModeloLogico desde(DiagramaLogico diagrama) {
        ModeloLogico m = new ModeloLogico();
        m.nombre = diagrama.getNomeFormatado();
        for (Tabela t : diagrama.getListaDeTabelas()) {
            Tabla tabla = new Tabla();
            tabla.nombre = limpiar(t.getTexto());
            tabla.comentario = texto(t.getTextoAdicional());
            for (Campo c : t.getCampos()) {
                if (c.isSeparador()) {
                    continue;
                }
                Columna col = new Columna();
                col.nombre = limpiar(c.getTexto());
                col.tipo = texto(c.getTipo()).trim();
                col.complemento = texto(c.getComplemento()).trim();
                col.comentario = texto(c.getDicionario()).trim();
                col.esLlave = c.isKey();
                col.esForanea = c.isFkey();
                col.esUnica = c.isUnique();
                tabla.columnas.add(col);
            }
            for (Constraint k : t.getConstraints()) {
                switch (k.getTipo()) {
                    case tpPK:
                        tabla.nombreLlavePrimaria = k.isNomeada() ? texto(k.getNome()) : "";
                        k.getCamposDeOrigem().stream().filter(c -> c != null).forEach(c -> tabla.llavePrimaria.add(limpiar(c.getTexto())));
                        break;
                    case tpUNIQUE:
                        List<String> u = new ArrayList<>();
                        k.getCamposDeOrigem().stream().filter(c -> c != null).forEach(c -> u.add(limpiar(c.getTexto())));
                        if (!u.isEmpty()) {
                            tabla.unicas.add(u);
                        }
                        break;
                    case tpFK:
                        // En brModelo una FK guarda: origen = columnas de la tabla referenciada,
                        // destino = columnas de ESTA tabla.
                        Foranea f = new Foranea();
                        f.nombre = k.isNomeada() ? texto(k.getNome()) : "";
                        Tabela ref = k.getTabelaDeOrigem();
                        f.tablaDestino = ref == null ? "?" : limpiar(ref.getTexto());
                        for (int i = 0; i < k.getCamposDeDestino().size(); i++) {
                            Campo local = k.getCamposDeDestino().get(i);
                            Campo remoto = i < k.getCamposDeOrigem().size() ? k.getCamposDeOrigem().get(i) : null;
                            f.columnas.add(local == null ? "?" : limpiar(local.getTexto()));
                            f.columnasDestino.add(remoto == null ? "?" : limpiar(remoto.getTexto()));
                        }
                        f.alBorrar = texto(k.getDdlOnDelete()).trim();
                        f.alActualizar = texto(k.getDdlOnUpdate()).trim();
                        tabla.foraneas.add(f);
                        break;
                }
            }
            // Si no se dibujo una constraint PK, se toman las columnas marcadas como llave
            if (tabla.llavePrimaria.isEmpty()) {
                tabla.columnas.stream().filter(c -> c.esLlave).forEach(c -> tabla.llavePrimaria.add(c.nombre));
            }
            // La llave compuesta se escribe en el orden de las columnas (id_recibo, clave_concepto)
            tabla.llavePrimaria.sort((x, y) -> Integer.compare(indiceDe(tabla, x), indiceDe(tabla, y)));
            m.tablas.add(tabla);
        }
        return m;
    }

    /** Orden en que se pueden crear las tablas: primero las que no apuntan a nadie. */
    public List<Tabla> ordenDeCreacion() {
        List<Tabla> pendientes = new ArrayList<>(tablas);
        List<Tabla> orden = new ArrayList<>();
        while (!pendientes.isEmpty()) {
            Tabla lista = null;
            for (Tabla t : pendientes) {
                boolean depende = t.foraneas.stream().anyMatch(f -> !f.tablaDestino.equalsIgnoreCase(t.nombre)
                        && pendientes.stream().anyMatch(p -> p.nombre.equalsIgnoreCase(f.tablaDestino)));
                if (!depende) {
                    lista = t;
                    break;
                }
            }
            if (lista == null) {           // ciclo: se agrega el resto como esta (las FK van al final)
                orden.addAll(pendientes);
                break;
            }
            orden.add(lista);
            pendientes.remove(lista);
        }
        return orden;
    }

    private static int indiceDe(Tabla t, String columna) {
        for (int i = 0; i < t.columnas.size(); i++) {
            if (t.columnas.get(i).nombre.equalsIgnoreCase(columna)) {
                return i;
            }
        }
        return Integer.MAX_VALUE;
    }

    static String texto(String s) {
        return s == null ? "" : s;
    }

    /** Los nombres no llevan espacios ni saltos de linea en SQL. */
    static String limpiar(String s) {
        return texto(s).trim().replaceAll("\\s+", "_");
    }

    // ---------------------------------------------------------------- JSON (para el MCP)
    public String aJson() {
        StringBuilder sb = new StringBuilder("{\"nombre\":").append(Json.cadena(nombre)).append(",\"tablas\":[");
        for (int i = 0; i < tablas.size(); i++) {
            Tabla t = tablas.get(i);
            if (i > 0) {
                sb.append(',');
            }
            sb.append("{\"nombre\":").append(Json.cadena(t.nombre))
                    .append(",\"llave_primaria\":").append(Json.lista(t.llavePrimaria))
                    .append(",\"columnas\":[");
            for (int j = 0; j < t.columnas.size(); j++) {
                Columna c = t.columnas.get(j);
                if (j > 0) {
                    sb.append(',');
                }
                sb.append("{\"nombre\":").append(Json.cadena(c.nombre))
                        .append(",\"tipo\":").append(Json.cadena(c.tipo))
                        .append(",\"complemento\":").append(Json.cadena(c.complemento))
                        .append(",\"llave\":").append(c.esLlave)
                        .append(",\"foranea\":").append(c.esForanea)
                        .append(",\"unica\":").append(c.esUnica).append('}');
            }
            sb.append("],\"foraneas\":[");
            for (int j = 0; j < t.foraneas.size(); j++) {
                Foranea f = t.foraneas.get(j);
                if (j > 0) {
                    sb.append(',');
                }
                sb.append("{\"columnas\":").append(Json.lista(f.columnas))
                        .append(",\"tabla_destino\":").append(Json.cadena(f.tablaDestino))
                        .append(",\"columnas_destino\":").append(Json.lista(f.columnasDestino)).append('}');
            }
            sb.append("]}");
        }
        return sb.append("]}").toString();
    }
}
