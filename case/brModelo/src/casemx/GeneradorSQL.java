/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Genera el script de creacion (DDL) del modelo logico para cuatro manejadores.
 * El modelo se dibuja con tipos "genericos" (INTEGER, VARCHAR(n), NUMERIC(p,s), BOOLEAN,
 * TIMESTAMP, TEXT, UUID, JSONB) y aqui se traducen al tipo de cada manejador.
 *
 * Orden del script:
 *   1. CREATE TABLE en orden de dependencia (llave primaria y unicas adentro)
 *   2. ALTER TABLE ... FOREIGN KEY al final (asi no importa el orden ni las recursivas)
 *   3. Comentarios (diccionario de datos) donde el manejador los soporta
 */
package casemx;

import casemx.ModeloLogico.Columna;
import casemx.ModeloLogico.Foranea;
import casemx.ModeloLogico.Tabla;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class GeneradorSQL {

    public enum Manejador {
        POSTGRESQL("PostgreSQL"), SQLSERVER("SQL Server"), MYSQL("MySQL / MariaDB"), ORACLE("Oracle");
        public final String nombre;

        Manejador(String n) {
            nombre = n;
        }

        public static Manejador de(String s) {
            String x = s == null ? "" : s.trim().toLowerCase().replace(" ", "").replace("_", "");
            switch (x) {
                case "sqlserver": case "mssql": case "tsql": return SQLSERVER;
                case "mysql": case "mariadb": return MYSQL;
                case "oracle": case "plsql": return ORACLE;
                default: return POSTGRESQL;
            }
        }
    }

    /** Palabras que no pueden ser nombre de columna sin comillas en alguno de los cuatro. */
    private static final Set<String> RESERVADAS = new HashSet<>(Arrays.asList(
            "USER", "ORDER", "GROUP", "TABLE", "DATE", "NUMBER", "LEVEL", "COMMENT", "SIZE", "KEY", "VALUE",
            "SELECT", "FROM", "WHERE", "INDEX", "CHECK", "DEFAULT", "COLUMN", "ROW", "ROWS", "UID", "FILE",
            "MODE", "ACCESS", "RESOURCE", "SESSION", "START", "TRIGGER", "VIEW", "ALL", "END", "TO", "PERCENT"));

    private final ModeloLogico modelo;
    private final Manejador m;
    /** Lo que no se pudo traducir; se escribe al principio del script para que se revise. */
    private final List<String> avisos = new ArrayList<>();
    private boolean restrictOmitido = false;

    public GeneradorSQL(ModeloLogico modelo, Manejador manejador) {
        this.modelo = modelo;
        this.m = manejador;
    }

    public String generar() {
        List<String> cuerpo = new ArrayList<>();
        for (Tabla t : modelo.ordenDeCreacion()) {
            cuerpo.addAll(crearTabla(t));
            cuerpo.add("");
        }
        List<String> fks = new ArrayList<>();
        for (Tabla t : modelo.tablas) {
            for (Foranea f : t.foraneas) {
                fks.add(llaveForanea(t, f));
            }
        }
        if (!fks.isEmpty()) {
            cuerpo.add("-- Llaves foraneas (al final para no depender del orden de las tablas)");
            cuerpo.addAll(fks);
            cuerpo.add("");
        }
        cuerpo.addAll(comentarios());

        if (restrictOmitido) {
            avisos.add(m.nombre + " no tiene ON DELETE RESTRICT: se omite y queda la regla por omision NO ACTION, que tambien impide borrar el padre.");
        }
        List<String> todo = new ArrayList<>();
        todo.add("-- ==========================================================================");
        todo.add("-- " + modelo.nombre + " · script para " + m.nombre);
        todo.add("-- Generado por brModelo (edicion CASE) desde el modelo logico.");
        todo.add("-- ==========================================================================");
        if (!avisos.isEmpty()) {
            todo.add("-- REVISAR antes de ejecutar:");
            avisos.forEach(a -> todo.add("--   * " + a));
        }
        todo.add("");
        todo.addAll(cuerpo);
        return String.join("\n", todo);
    }

    private List<String> crearTabla(Tabla t) {
        List<String> lineas = new ArrayList<>();
        if (!t.comentario.isEmpty()) {
            lineas.add("-- " + t.comentario.replace("\n", " "));
        }
        lineas.add("CREATE TABLE " + nombre(t.nombre) + " (");
        List<String> partes = new ArrayList<>();
        boolean identidadUsada = false;
        for (Columna c : t.columnas) {
            boolean identidad = !identidadUsada && esIdentidad(t, c);
            identidadUsada |= identidad;
            partes.add("    " + columna(t, c, identidad));
        }
        if (!t.llavePrimaria.isEmpty()) {
            String n = t.nombreLlavePrimaria.isEmpty() ? "pk_" + t.nombre : t.nombreLlavePrimaria;
            partes.add("    CONSTRAINT " + nombre(n) + " PRIMARY KEY (" + nombres(t.llavePrimaria) + ")");
        }
        for (List<String> u : t.unicas) {
            String n = "uq_" + t.nombre + "_" + String.join("_", u);
            partes.add("    CONSTRAINT " + nombre(corto(n)) + " UNIQUE (" + nombres(u) + ")");
        }
        lineas.add(String.join(",\n", partes));
        lineas.add(m == Manejador.MYSQL ? ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;" : ");");
        return lineas;
    }

    private String columna(Tabla t, Columna c, boolean identidad) {
        String tipo = tipo(c.tipo, t.nombre + "." + c.nombre);
        StringBuilder sb = new StringBuilder(nombre(c.nombre)).append(' ');
        if (identidad) {
            switch (m) {
                case POSTGRESQL: sb.append(tipo).append(" GENERATED BY DEFAULT AS IDENTITY"); break;
                case SQLSERVER: sb.append(tipo).append(" IDENTITY(1,1)"); break;
                case MYSQL: sb.append(tipo).append(" AUTO_INCREMENT"); break;
                case ORACLE: sb.append(tipo).append(" GENERATED BY DEFAULT AS IDENTITY"); break;
            }
        } else {
            sb.append(tipo);
        }
        String comp = complemento(c.complemento, t.nombre + "." + c.nombre);
        boolean enLlave = t.llavePrimaria.stream().anyMatch(p -> p.equalsIgnoreCase(c.nombre));
        if (enLlave && !comp.toUpperCase().contains("NOT NULL")) {
            comp = ("NOT NULL " + comp).trim();
        }
        if (!comp.isEmpty()) {
            sb.append(' ').append(comp);
        }
        if (m == Manejador.MYSQL && !c.comentario.isEmpty()) {
            sb.append(" COMMENT '").append(c.comentario.replace("'", "''").replace("\n", " ")).append('\'');
        }
        return sb.toString();
    }

    private boolean esIdentidad(Tabla t, Columna c) {
        if (t.llavePrimaria.size() != 1 || !t.llavePrimaria.get(0).equalsIgnoreCase(c.nombre) || c.esForanea) {
            return false;
        }
        String tipo = c.tipo.toUpperCase();
        boolean entero = tipo.startsWith("INT") || tipo.startsWith("BIGINT") || tipo.startsWith("SMALLINT") || tipo.startsWith("SERIAL");
        return entero && c.nombre.toLowerCase().startsWith("id") && !c.complemento.toUpperCase().contains("DEFAULT");
    }

    private String llaveForanea(Tabla t, Foranea f) {
        String n = f.nombre.isEmpty() ? "fk_" + t.nombre + "_" + String.join("_", f.columnas) : f.nombre;
        StringBuilder sb = new StringBuilder("ALTER TABLE ").append(nombre(t.nombre))
                .append(" ADD CONSTRAINT ").append(nombre(corto(n)))
                .append(" FOREIGN KEY (").append(nombres(f.columnas)).append(") REFERENCES ")
                .append(nombre(f.tablaDestino)).append(" (").append(nombres(f.columnasDestino)).append(')');
        String borrar = f.alBorrar.toUpperCase();
        if (!borrar.isEmpty() && !borrar.contains("NO ACTION")) {
            if ((m == Manejador.ORACLE || m == Manejador.SQLSERVER) && borrar.contains("RESTRICT")) {
                // Oracle y SQL Server no tienen RESTRICT: su regla por omision (NO ACTION) hace lo mismo
                restrictOmitido = true;
            } else {
                sb.append(' ').append(borrar.startsWith("ON DELETE") ? borrar : "ON DELETE " + borrar);
            }
        }
        String act = f.alActualizar.toUpperCase();
        if (!act.isEmpty() && !act.contains("NO ACTION") && m != Manejador.ORACLE) {
            sb.append(' ').append(act.startsWith("ON UPDATE") ? act : "ON UPDATE " + act);
        }
        return sb.append(';').toString();
    }

    private List<String> comentarios() {
        List<String> res = new ArrayList<>();
        if (m != Manejador.POSTGRESQL && m != Manejador.ORACLE) {
            return res;
        }
        for (Tabla t : modelo.tablas) {
            if (!t.comentario.isEmpty()) {
                res.add("COMMENT ON TABLE " + nombre(t.nombre) + " IS '" + t.comentario.replace("'", "''").replace("\n", " ") + "';");
            }
            for (Columna c : t.columnas) {
                if (!c.comentario.isEmpty()) {
                    res.add("COMMENT ON COLUMN " + nombre(t.nombre) + "." + nombre(c.nombre) + " IS '"
                            + c.comentario.replace("'", "''").replace("\n", " ") + "';");
                }
            }
        }
        if (!res.isEmpty()) {
            res.add(0, "-- Diccionario de datos");
        }
        return res;
    }

    // ------------------------------------------------------------------ tipos

    private static final Pattern TIPO = Pattern.compile("^\\s*([A-Za-z_ ]+?)\\s*(\\(([^)]*)\\))?\\s*$");

    String tipo(String generico, String donde) {
        if (generico == null || generico.trim().isEmpty()) {
            avisos.add(donde + " no tiene tipo; se puso VARCHAR(100).");
            generico = "VARCHAR(100)";
        }
        Matcher x = TIPO.matcher(generico);
        if (!x.matches()) {
            return generico;
        }
        String base = x.group(1).trim().toUpperCase();
        String args = x.group(3) == null ? null : x.group(3).trim();
        String conArgs = args == null ? "" : "(" + args + ")";
        switch (base) {
            case "INT": case "INTEGER": case "SERIAL":
                return m == Manejador.ORACLE ? "NUMBER(10)" : (m == Manejador.SQLSERVER || m == Manejador.MYSQL ? "INT" : "INTEGER");
            case "SMALLINT": case "SMALLSERIAL":
                return m == Manejador.ORACLE ? "NUMBER(5)" : "SMALLINT";
            case "BIGINT": case "BIGSERIAL":
                return m == Manejador.ORACLE ? "NUMBER(19)" : "BIGINT";
            case "NUMERIC": case "DECIMAL": case "NUMBER":
                if (m == Manejador.ORACLE) return "NUMBER" + conArgs;
                return (m == Manejador.POSTGRESQL ? "NUMERIC" : "DECIMAL") + conArgs;
            case "REAL": case "FLOAT": case "DOUBLE": case "DOUBLE PRECISION":
                switch (m) {
                    case SQLSERVER: return "FLOAT";
                    case MYSQL: return "DOUBLE";
                    case ORACLE: return "BINARY_DOUBLE";
                    default: return "DOUBLE PRECISION";
                }
            case "VARCHAR": case "CHARACTER VARYING": case "NVARCHAR": case "VARCHAR2":
                switch (m) {
                    case SQLSERVER: return "NVARCHAR" + conArgs;
                    case ORACLE: return "VARCHAR2(" + (args == null ? "255" : args) + " CHAR)";
                    default: return "VARCHAR" + (args == null ? "(255)" : conArgs);
                }
            case "CHAR": case "CHARACTER": case "NCHAR":
                if (m == Manejador.ORACLE) return "CHAR(" + (args == null ? "1" : args) + " CHAR)";
                if (m == Manejador.SQLSERVER) return "NCHAR" + conArgs;
                return "CHAR" + conArgs;
            case "TEXT": case "CLOB":
                switch (m) {
                    case SQLSERVER: return "NVARCHAR(MAX)";
                    case ORACLE: return "CLOB";
                    default: return "TEXT";
                }
            case "BOOLEAN": case "BOOL": case "BIT":
                switch (m) {
                    case SQLSERVER: return "BIT";
                    case ORACLE: return "NUMBER(1)";
                    default: return "BOOLEAN";
                }
            case "DATE":
                return "DATE";
            case "TIME":
                if (m == Manejador.ORACLE) {
                    avisos.add(donde + ": Oracle no tiene tipo TIME; se uso INTERVAL DAY TO SECOND.");
                    return "INTERVAL DAY(0) TO SECOND(0)";
                }
                return "TIME";
            case "TIMESTAMP": case "DATETIME": case "DATETIME2": case "TIMESTAMP WITHOUT TIME ZONE":
                switch (m) {
                    case SQLSERVER: return "DATETIME2";
                    case MYSQL: return "DATETIME";
                    default: return "TIMESTAMP";
                }
            case "UUID": case "UNIQUEIDENTIFIER":
                switch (m) {
                    case SQLSERVER: return "UNIQUEIDENTIFIER";
                    case MYSQL: return "CHAR(36)";
                    case ORACLE: return "VARCHAR2(36 CHAR)";
                    default: return "UUID";
                }
            case "JSON": case "JSONB":
                switch (m) {
                    case SQLSERVER: return "NVARCHAR(MAX)";
                    case MYSQL: return "JSON";
                    case ORACLE: return "CLOB";
                    default: return "JSONB";
                }
            default:
                return generico.trim();
        }
    }

    // ------------------------------------------------------------- complementos

    /** Traduce DEFAULT y CHECK escritos para PostgreSQL al dialecto pedido. */
    String complemento(String comp, String donde) {
        if (comp == null || comp.isEmpty()) {
            return "";
        }
        String c = comp;
        if (m != Manejador.POSTGRESQL) {
            c = quitarChecksExclusivosDePostgres(c, donde);
        }
        switch (m) {
            case SQLSERVER:
                c = c.replaceAll("(?i)DEFAULT\\s+TRUE", "DEFAULT 1").replaceAll("(?i)DEFAULT\\s+FALSE", "DEFAULT 0")
                        .replaceAll("(?i)now\\(\\)|CURRENT_TIMESTAMP", "SYSDATETIME()")
                        .replaceAll("(?i)current_date", "CAST(GETDATE() AS DATE)");
                break;
            case MYSQL:
                c = c.replaceAll("(?i)now\\(\\)", "CURRENT_TIMESTAMP").replaceAll("(?i)DEFAULT\\s+current_date", "DEFAULT (CURRENT_DATE)");
                break;
            case ORACLE:
                c = c.replaceAll("(?i)DEFAULT\\s+TRUE", "DEFAULT 1").replaceAll("(?i)DEFAULT\\s+FALSE", "DEFAULT 0")
                        .replaceAll("(?i)now\\(\\)|CURRENT_TIMESTAMP", "SYSTIMESTAMP")
                        .replaceAll("(?i)current_date", "TRUNC(SYSDATE)");
                // En Oracle el DEFAULT va antes que NOT NULL
                Matcher d = Pattern.compile("(?i)(NOT NULL)\\s+(DEFAULT\\s+\\S+)").matcher(c);
                if (d.find()) {
                    c = d.replaceFirst("$2 $1");
                }
                break;
            default:
        }
        return c.trim();
    }

    private String quitarChecksExclusivosDePostgres(String c, String donde) {
        StringBuilder res = new StringBuilder();
        int i = 0;
        String may = c.toUpperCase();
        while (i < c.length()) {
            int k = may.indexOf("CHECK", i);
            if (k < 0) {
                res.append(c.substring(i));
                break;
            }
            int abre = c.indexOf('(', k);
            if (abre < 0) {
                res.append(c.substring(i));
                break;
            }
            int nivel = 0;
            int cierra = abre;
            for (; cierra < c.length(); cierra++) {
                if (c.charAt(cierra) == '(') nivel++;
                if (c.charAt(cierra) == ')' && --nivel == 0) break;
            }
            String check = c.substring(k, Math.min(cierra + 1, c.length()));
            res.append(c, i, k);
            if (check.contains("~") || check.contains("::") || check.toUpperCase().contains("ILIKE")) {
                avisos.add(donde + ": se quito " + check + " (usa operadores propios de PostgreSQL).");
            } else {
                res.append(check);
            }
            i = cierra + 1;
        }
        return res.toString().replaceAll("\\s+", " ");
    }

    // ------------------------------------------------------------------ nombres

    String nombre(String n) {
        if (!RESERVADAS.contains(n.toUpperCase()) && n.matches("[A-Za-z_][A-Za-z0-9_]*")) {
            return n;
        }
        switch (m) {
            case SQLSERVER: return "[" + n + "]";
            case MYSQL: return "`" + n + "`";
            default: return "\"" + n + "\"";
        }
    }

    private String nombres(List<String> l) {
        List<String> r = new ArrayList<>();
        l.forEach(x -> r.add(nombre(x)));
        return String.join(", ", r);
    }

    /** MySQL limita los nombres de restricciones a 64 caracteres. */
    private static String corto(String n) {
        return n.length() <= 60 ? n : n.substring(0, 60);
    }
}
