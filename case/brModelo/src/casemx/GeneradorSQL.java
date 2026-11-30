/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Genera el script de creacion (DDL) del modelo logico para la misma familia de manejadores
 * que trae SAP PowerDesigner (y SQLite, Firebird y ANSI generico).
 *
 * El modelo se dibuja con tipos "genéricos" (INTEGER, VARCHAR(n), NUMERIC(p,s), BOOLEAN,
 * TIMESTAMP, TEXT, UUID, JSONB) y aqui se traducen al tipo de cada manejador.
 *
 * TODO lo que cambia de un manejador a otro esta en dialecto(): una ficha por manejador.
 * El resto del archivo es igual para todos.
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
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class GeneradorSQL {

    /** Manejadores, en orden alfabetico como en la lista de SAP PowerDesigner. */
    public enum Manejador {
        REDSHIFT("redshift", "Amazon Redshift"),
        HIVE("hive", "Apache Hive 3"),
        FIREBIRD("firebird", "Firebird 3 o posterior"),
        GREENPLUM("greenplum", "Greenplum 6"),
        DB2("db2", "IBM Db2 11.5 para LUW"),
        DB2ZOS("db2zos", "IBM Db2 13 para z/OS"),
        INFORMIX("informix", "IBM Informix 14"),
        NETEZZA("netezza", "IBM Netezza"),
        MARIADB("mariadb", "MariaDB 10.7 o posterior"),
        ACCESS("access", "Microsoft Access 2016 o posterior"),
        AZURE("azure", "Microsoft Azure SQL Database"),
        SQLSERVER("sqlserver", "Microsoft SQL Server 2017 o posterior"),
        MYSQL("mysql", "MySQL 8"),
        ORACLE("oracle", "Oracle Database 19c"),
        POSTGRESQL("postgresql", "PostgreSQL 12 o posterior"),
        ASE("ase", "SAP ASE 16 (Sybase)"),
        HANA("hana", "SAP HANA 2.0"),
        SQLANYWHERE("sqlanywhere", "SAP SQL Anywhere 17"),
        SQLITE("sqlite", "SQLite 3"),
        TERADATA("teradata", "Teradata 17"),
        ANSI("ansi", "ANSI SQL:2003 (genérico)");

        public final String id;
        public final String nombre;

        Manejador(String id, String nombre) {
            this.id = id;
            this.nombre = nombre;
        }

        /** Acepta el id, el nombre o un apodo comun ("mssql", "sybase", "postgres"...). */
        public static Manejador de(String s) {
            String x = s == null ? "" : s.trim().toLowerCase().replaceAll("[\\s_\\-/.]", "");
            if (x.isEmpty()) {
                return POSTGRESQL;
            }
            for (Manejador m : values()) {
                if (m.id.equals(x) || m.nombre.toLowerCase().replaceAll("[\\s_\\-/.]", "").equals(x)) {
                    return m;
                }
            }
            switch (x) {
                case "postgres": case "pg": case "pgsql": return POSTGRESQL;
                case "mssql": case "tsql": case "sqlsrv": return SQLSERVER;
                case "azuresql": case "azuresqldatabase": return AZURE;
                case "msaccess": case "jet": return ACCESS;
                case "plsql": case "oracledatabase": return ORACLE;
                case "db2luw": case "ibmdb2": return DB2;
                case "zos": return DB2ZOS;
                case "sybase": case "sybasease": case "sapase": return ASE;
                case "saphana": return HANA;
                case "asa": case "sybaseasa": case "sapsqlanywhere": return SQLANYWHERE;
                case "interbase": return FIREBIRD;
                case "amazonredshift": return REDSHIFT;
                case "apachehive": return HIVE;
                case "sql": case "odbc": case "estandar": case "estándar": return ANSI;
                default:
            }
            StringBuilder ids = new StringBuilder();
            for (Manejador m : values()) {
                ids.append(ids.length() == 0 ? "" : ", ").append(m.id);
            }
            throw new IllegalArgumentException("Manejador desconocido '" + s + "'. Use uno de: " + ids);
        }
    }

    // ------------------------------------------------------------ ficha de cada manejador

    /** Clases de tipo del modelo; cada ficha da su traduccion EN ESTE ORDEN. */
    enum Clase { ENTERO, ENTERO_CHICO, ENTERO_GRANDE, DECIMAL, FLOTANTE, VARCHAR, CHAR, TEXTO, BOOLEANO, FECHA, HORA, FECHA_HORA, UUID, JSON }

    /** Que reglas ON DELETE / ON UPDATE acepta. */
    enum Acciones { TODAS, SIN_RESTRICT, SOLO_CASCADE, NINGUNA }

    /** Donde van los comentarios del diccionario de datos. */
    enum Comentarios { COMMENT_ON, EN_LINEA, PROPIEDAD_EXTENDIDA, NINGUNO }

    /** Que hacer con una UNIQUE cuyas columnas aceptan NULL (no todos admiten varios NULL). */
    enum UnicaConNulos { NORMAL, INDICE_FILTRADO, EXCLUDE_NULL_KEYS, WHERE_NOT_NULL, INDICE, INDICE_TERADATA, UN_SOLO_NULO }

    static class Dialecto {
        String[] tipos;                      // en el orden de Clase; %s = lo que va entre parentesis
        String identidad = "";               // con {t} se pega al tipo; sin {t} reemplaza el tipo; "" = no hay
        boolean identidadSinNotNull;         // SAP ASE: IDENTITY no acepta ademas NOT NULL
        boolean pkEnLinea;                   // SQLite: INTEGER PRIMARY KEY AUTOINCREMENT
        boolean fkDentroDeTabla;             // SQLite no tiene ALTER TABLE ... ADD CONSTRAINT
        Acciones acciones = Acciones.TODAS;
        boolean onUpdate = true;
        Comentarios comentarios = Comentarios.NINGUNO;
        String ahora = "CURRENT_TIMESTAMP";
        String hoy = "CURRENT_DATE";
        String verdadero = "TRUE";
        String falso = "FALSE";
        String abre = "\"";
        String cierra = "\"";
        int largoNombre = 128;
        boolean checks = true;               // false: el manejador no tiene CHECK
        boolean checksDePostgres;            // true: se dejan los CHECK con ~, :: o ILIKE
        boolean complementos = true;         // false (Hive): no hace cumplir NOT NULL, DEFAULT ni CHECK
        String crearTabla = "CREATE TABLE";
        String finTabla = "";                // ENGINE=..., STORED AS ORC
        String distribución = "";            // Greenplum / Netezza
        String terminador = ";";
        String sufijoRestriccion = "";       // Hive: DISABLE NOVALIDATE
        boolean nombreRestriccionAlFinal;    // Informix: PRIMARY KEY (x) CONSTRAINT pk_t
        UnicaConNulos unicaConNulos = UnicaConNulos.NORMAL;
        String preambulo = "";
        List<String> notas = new ArrayList<>();
    }

    static Dialecto dialecto(Manejador m) {
        Dialecto d = new Dialecto();
        switch (m) {
            case POSTGRESQL:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "NUMERIC(%s)", "DOUBLE PRECISION", "VARCHAR(%s)", "CHAR(%s)",
                    "TEXT", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "UUID", "JSONB"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY";
                d.comentarios = Comentarios.COMMENT_ON;
                d.ahora = "now()";
                d.largoNombre = 63;
                d.checksDePostgres = true;
                break;
            case GREENPLUM:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "NUMERIC(%s)", "DOUBLE PRECISION", "VARCHAR(%s)", "CHAR(%s)",
                    "TEXT", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "UUID", "JSONB"};
                d.identidad = "SERIAL";
                d.comentarios = Comentarios.COMMENT_ON;
                d.ahora = "now()";
                d.largoNombre = 63;
                d.checksDePostgres = true;
                d.distribución = "greenplum";
                d.notas.add("Greenplum acepta las llaves foráneas pero no las hace cumplir: la integridad la cuida la carga.");
                d.notas.add("Las tablas con UNIQUE además de la llave se reparten como REPLICATED (Greenplum exige que la UNIQUE incluya la llave de distribución).");
                break;
            case REDSHIFT:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE PRECISION", "VARCHAR(%s)", "CHAR(%s)",
                    "VARCHAR(65535)", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "CHAR(36)", "SUPER"};
                d.identidad = "{t} IDENTITY(1,1)";
                d.acciones = Acciones.NINGUNA;
                d.onUpdate = false;
                d.comentarios = Comentarios.COMMENT_ON;
                d.ahora = "GETDATE()";
                d.largoNombre = 127;
                d.checks = false;
                d.notas.add("Redshift guarda PRIMARY KEY, UNIQUE y FOREIGN KEY solo como información para el optimizador: no las hace cumplir.");
                d.notas.add("En Redshift el largo de VARCHAR se mide en bytes: con acentos (UTF-8) conviene ampliarlo.");
                break;
            case HIVE:
                d.tipos = new String[]{"INT", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE", "VARCHAR(%s)", "CHAR(%s)",
                    "STRING", "BOOLEAN", "DATE", "STRING", "TIMESTAMP", "STRING", "STRING"};
                d.acciones = Acciones.NINGUNA;
                d.onUpdate = false;
                d.comentarios = Comentarios.EN_LINEA;
                d.abre = "`";
                d.cierra = "`";
                d.complementos = false;
                d.finTabla = " STORED AS ORC";
                d.sufijoRestriccion = " DISABLE NOVALIDATE";
                d.notas.add("Hive no hace cumplir llaves, NOT NULL, DEFAULT ni CHECK: las llaves van como DISABLE NOVALIDATE (informativas) y lo demás se omite.");
                break;
            case FIREBIRD:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "NUMERIC(%s)", "DOUBLE PRECISION", "VARCHAR(%s)", "CHAR(%s)",
                    "BLOB SUB_TYPE TEXT", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "CHAR(36)", "BLOB SUB_TYPE TEXT"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY";
                d.acciones = Acciones.SIN_RESTRICT;
                d.comentarios = Comentarios.COMMENT_ON;
                d.largoNombre = 31;
                break;
            case DB2:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE", "VARCHAR(%s)", "CHAR(%s)",
                    "CLOB", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "CHAR(36)", "CLOB"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY";
                d.onUpdate = false;
                d.comentarios = Comentarios.COMMENT_ON;
                d.ahora = "CURRENT TIMESTAMP";
                d.hoy = "CURRENT DATE";
                d.unicaConNulos = UnicaConNulos.EXCLUDE_NULL_KEYS;
                break;
            case DB2ZOS:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE", "VARCHAR(%s)", "CHAR(%s)",
                    "CLOB", "SMALLINT", "DATE", "TIME", "TIMESTAMP", "CHAR(36)", "CLOB"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY";
                d.onUpdate = false;
                d.comentarios = Comentarios.COMMENT_ON;
                d.ahora = "CURRENT TIMESTAMP";
                d.hoy = "CURRENT DATE";
                d.verdadero = "1";
                d.falso = "0";
                d.unicaConNulos = UnicaConNulos.WHERE_NOT_NULL;
                d.notas.add("Las tablas se crean en espacios de tablas implícitos; si su DBA usa bases y tablespaces propios, agregue IN base.espacio.");
                break;
            case INFORMIX:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "FLOAT", "VARCHAR(%s)", "CHAR(%s)",
                    "LVARCHAR(32739)", "BOOLEAN", "DATE", "DATETIME HOUR TO SECOND", "DATETIME YEAR TO SECOND", "CHAR(36)", "LVARCHAR(32739)"};
                d.identidad = "SERIAL";
                d.acciones = Acciones.SOLO_CASCADE;
                d.onUpdate = false;
                d.ahora = "CURRENT YEAR TO SECOND";
                d.hoy = "TODAY";
                d.verdadero = "'t'";
                d.falso = "'f'";
                d.nombreRestriccionAlFinal = true;
                d.unicaConNulos = UnicaConNulos.UN_SOLO_NULO;
                d.notas.add("Para los nombres entre comillas dobles active DELIMIDENT=y en el cliente.");
                break;
            case NETEZZA:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "NUMERIC(%s)", "DOUBLE PRECISION", "NVARCHAR(%s)", "NCHAR(%s)",
                    "NVARCHAR(16000)", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "CHAR(36)", "NVARCHAR(16000)"};
                d.acciones = Acciones.NINGUNA;
                d.onUpdate = false;
                d.comentarios = Comentarios.COMMENT_ON;
                d.checks = false;
                d.distribución = "netezza";
                d.notas.add("Netezza acepta PRIMARY KEY, UNIQUE y FOREIGN KEY pero no las hace cumplir.");
                break;
            case MYSQL:
            case MARIADB:
                d.tipos = new String[]{"INT", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE", "VARCHAR(%s)", "CHAR(%s)",
                    "TEXT", "BOOLEAN", "DATE", "TIME", "DATETIME", m == Manejador.MARIADB ? "UUID" : "CHAR(36)", "JSON"};
                d.identidad = "{t} AUTO_INCREMENT";
                d.comentarios = Comentarios.EN_LINEA;
                d.hoy = "(CURRENT_DATE)";
                d.abre = "`";
                d.cierra = "`";
                d.largoNombre = 64;
                d.finTabla = " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4";
                break;
            case ACCESS:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE", "VARCHAR(%s)", "CHAR(%s)",
                    "LONGTEXT", "YESNO", "DATETIME", "DATETIME", "DATETIME", "GUID", "LONGTEXT"};
                d.identidad = "COUNTER";
                d.acciones = Acciones.SIN_RESTRICT;
                d.ahora = "Now()";
                d.hoy = "Date()";
                d.abre = "[";
                d.cierra = "]";
                d.largoNombre = 64;
                d.notas.add("Ejecute una sentencia a la vez y en modo ANSI-92 (ADO / OLE DB): es el que admite DEFAULT, CHECK y ON DELETE.");
                break;
            case SQLSERVER:
            case AZURE:
                d.tipos = new String[]{"INT", "SMALLINT", "BIGINT", "DECIMAL(%s)", "FLOAT", "NVARCHAR(%s)", "NCHAR(%s)",
                    "NVARCHAR(MAX)", "BIT", "DATE", "TIME", "DATETIME2", "UNIQUEIDENTIFIER", "NVARCHAR(MAX)"};
                d.identidad = "{t} IDENTITY(1,1)";
                d.acciones = Acciones.SIN_RESTRICT;
                d.comentarios = Comentarios.PROPIEDAD_EXTENDIDA;
                d.ahora = "SYSDATETIME()";
                d.hoy = "CAST(GETDATE() AS DATE)";
                d.verdadero = "1";
                d.falso = "0";
                d.abre = "[";
                d.cierra = "]";
                d.unicaConNulos = UnicaConNulos.INDICE_FILTRADO;
                // sqlcmd arranca con QUOTED_IDENTIFIER apagado y los indices filtrados lo exigen
                d.preambulo = "SET ANSI_NULLS ON;\nSET QUOTED_IDENTIFIER ON;";
                break;
            case ORACLE:
                d.tipos = new String[]{"NUMBER(10)", "NUMBER(5)", "NUMBER(19)", "NUMBER(%s)", "BINARY_DOUBLE", "VARCHAR2(%s CHAR)", "CHAR(%s CHAR)",
                    "CLOB", "NUMBER(1)", "DATE", "INTERVAL DAY(0) TO SECOND(0)", "TIMESTAMP", "VARCHAR2(36 CHAR)", "CLOB"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY";
                d.acciones = Acciones.SIN_RESTRICT;
                d.onUpdate = false;
                d.comentarios = Comentarios.COMMENT_ON;
                d.ahora = "SYSTIMESTAMP";
                d.hoy = "TRUNC(SYSDATE)";
                d.verdadero = "1";
                d.falso = "0";
                break;
            case ASE:
                d.tipos = new String[]{"INT", "SMALLINT", "BIGINT", "NUMERIC(%s)", "FLOAT", "VARCHAR(%s)", "CHAR(%s)",
                    "TEXT", "BIT", "DATE", "TIME", "DATETIME", "CHAR(36)", "TEXT"};
                d.identidad = "{t} IDENTITY";
                d.identidadSinNotNull = true;
                d.acciones = Acciones.NINGUNA;
                d.onUpdate = false;
                d.ahora = "getdate()";
                d.hoy = "getdate()";
                d.verdadero = "1";
                d.falso = "0";
                d.largoNombre = 255;
                d.terminador = "\ngo";
                d.unicaConNulos = UnicaConNulos.UN_SOLO_NULO;
                d.preambulo = "set quoted_identifier on\ngo";
                d.notas.add("Pensado para isql: cada sentencia termina con go. El servidor debe usar el juego de caracteres utf8.");
                break;
            case HANA:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE", "NVARCHAR(%s)", "NVARCHAR(%s)",
                    "NCLOB", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "NVARCHAR(36)", "NCLOB"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY";
                d.comentarios = Comentarios.COMMENT_ON;
                d.largoNombre = 127;
                d.crearTabla = "CREATE COLUMN TABLE";
                break;
            case SQLANYWHERE:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "NUMERIC(%s)", "DOUBLE", "VARCHAR(%s)", "CHAR(%s)",
                    "LONG VARCHAR", "BIT", "DATE", "TIME", "TIMESTAMP", "UNIQUEIDENTIFIER", "LONG VARCHAR"};
                d.identidad = "{t} DEFAULT AUTOINCREMENT";
                d.comentarios = Comentarios.COMMENT_ON;
                d.ahora = "CURRENT TIMESTAMP";
                d.hoy = "CURRENT DATE";
                d.verdadero = "1";
                d.falso = "0";
                d.unicaConNulos = UnicaConNulos.INDICE;
                d.notas.add("SAP IQ usa este mismo dialecto.");
                break;
            case SQLITE:
                d.tipos = new String[]{"INTEGER", "INTEGER", "INTEGER", "NUMERIC(%s)", "REAL", "VARCHAR(%s)", "CHAR(%s)",
                    "TEXT", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "TEXT", "TEXT"};
                d.identidad = "INTEGER PRIMARY KEY AUTOINCREMENT";
                d.pkEnLinea = true;
                d.fkDentroDeTabla = true;
                d.verdadero = "1";
                d.falso = "0";
                d.largoNombre = 1000;
                d.preambulo = "PRAGMA foreign_keys = ON;";
                d.notas.add("SQLite no revisa los largos de VARCHAR ni los tipos: se dejan para documentar.");
                break;
            case TERADATA:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "FLOAT", "VARCHAR(%s) CHARACTER SET UNICODE",
                    "CHAR(%s) CHARACTER SET UNICODE", "CLOB CHARACTER SET UNICODE", "BYTEINT", "DATE", "TIME(0)", "TIMESTAMP(6)",
                    "CHAR(36)", "JSON"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY (START WITH 1 INCREMENT BY 1 NO CYCLE)";
                d.acciones = Acciones.NINGUNA;
                d.onUpdate = false;
                d.comentarios = Comentarios.COMMENT_ON;
                d.verdadero = "1";
                d.falso = "0";
                d.unicaConNulos = UnicaConNulos.INDICE_TERADATA;
                break;
            case ANSI:
            default:
                d.tipos = new String[]{"INTEGER", "SMALLINT", "BIGINT", "DECIMAL(%s)", "DOUBLE PRECISION", "VARCHAR(%s)", "CHAR(%s)",
                    "CLOB", "BOOLEAN", "DATE", "TIME", "TIMESTAMP", "CHAR(36)", "CLOB"};
                d.identidad = "{t} GENERATED BY DEFAULT AS IDENTITY";
                d.notas.add("SQL estándar: sirve de punto de partida para un manejador que no está en la lista.");
        }
        return d;
    }

    // ------------------------------------------------------------------ generador

    /** Palabras que no pueden ser nombre sin comillas en alguno de los manejadores. */
    private static final Set<String> RESERVADAS = new HashSet<>(Arrays.asList(
            "USER", "ORDER", "GROUP", "TABLE", "DATE", "TIME", "TIMESTAMP", "NUMBER", "LEVEL", "COMMENT", "SIZE", "KEY", "VALUE",
            "SELECT", "FROM", "WHERE", "INDEX", "CHECK", "DEFAULT", "COLUMN", "ROW", "ROWS", "UID", "FILE",
            "MODE", "ACCESS", "RESOURCE", "SESSION", "START", "TRIGGER", "VIEW", "ALL", "END", "TO", "PERCENT"));

    private final ModeloLogico modelo;
    private final Manejador m;
    private final Dialecto d;
    /** Lo que no se pudo traducir; se escribe al principio del script para que se revise. */
    private final Set<String> avisos = new LinkedHashSet<>();

    public GeneradorSQL(ModeloLogico modelo, Manejador manejador) {
        this.modelo = modelo;
        this.m = manejador;
        this.d = dialecto(manejador);
    }

    public String generar() {
        List<String> cuerpo = new ArrayList<>();
        for (Tabla t : modelo.ordenDeCreacion()) {
            cuerpo.addAll(crearTabla(t));
            cuerpo.add("");
        }
        if (!d.fkDentroDeTabla) {
            List<String> fks = new ArrayList<>();
            for (Tabla t : modelo.tablas) {
                for (Foranea f : t.foraneas) {
                    // Informix: ALTER TABLE t ADD CONSTRAINT FOREIGN KEY (...) REFERENCES ... CONSTRAINT fk_t
                    String agregar = d.nombreRestriccionAlFinal ? " ADD CONSTRAINT " : " ADD ";
                    fks.add("ALTER TABLE " + nombre(t.nombre) + agregar + restriccionForanea(t, f) + d.terminador);
                }
            }
            if (!fks.isEmpty()) {
                cuerpo.add("-- Llaves foráneas (al final para no depender del orden de las tablas)");
                cuerpo.addAll(fks);
                cuerpo.add("");
            }
        }
        cuerpo.addAll(comentarios());

        List<String> todo = new ArrayList<>();
        todo.add("-- ==========================================================================");
        todo.add("-- " + modelo.nombre + " · script para " + m.nombre);
        todo.add("-- Generado por brModelo (edición CASE) desde el modelo lógico.");
        todo.add("-- ==========================================================================");
        List<String> revisar = new ArrayList<>(d.notas);
        revisar.addAll(avisos);
        if (!revisar.isEmpty()) {
            todo.add("-- REVISAR antes de ejecutar:");
            revisar.forEach(a -> todo.add("--   * " + a));
        }
        todo.add("");
        if (!d.preambulo.isEmpty()) {
            todo.add(d.preambulo);
            todo.add("");
        }
        todo.addAll(cuerpo);
        return String.join("\n", todo);
    }

    private List<String> crearTabla(Tabla t) {
        List<String> lineas = new ArrayList<>();
        if (!t.comentario.isEmpty()) {
            lineas.add("-- " + t.comentario.replace("\n", " "));
        }
        lineas.add(d.crearTabla + " " + nombre(t.nombre) + " (");
        List<String> partes = new ArrayList<>();
        boolean identidadUsada = false;
        for (Columna c : t.columnas) {
            boolean identidad = !identidadUsada && esIdentidad(t, c);
            identidadUsada |= identidad;
            partes.add("    " + columna(t, c, identidad));
        }
        boolean pkYaEnColumna = identidadUsada && d.pkEnLinea && !d.identidad.isEmpty();
        if (!t.llavePrimaria.isEmpty() && !pkYaEnColumna) {
            String n = t.nombreLlavePrimaria.isEmpty() ? "pk_" + t.nombre : t.nombreLlavePrimaria;
            partes.add("    " + restriccion(n, "PRIMARY KEY (" + nombres(t.llavePrimaria) + ")"));
        }
        List<String> indicesAparte = new ArrayList<>();
        for (List<String> u : t.unicas) {
            String n = corto("uq_" + t.nombre + "_" + String.join("_", u));
            if (aceptaNulos(t, u) && d.unicaConNulos != UnicaConNulos.NORMAL && d.unicaConNulos != UnicaConNulos.UN_SOLO_NULO) {
                indicesAparte.add(indiceUnico(t, n, u));
            } else {
                if (aceptaNulos(t, u) && d.unicaConNulos == UnicaConNulos.UN_SOLO_NULO) {
                    avisos.add(t.nombre + " (" + String.join(", ", u) + "): " + m.nombre + " admite un solo NULL en una UNIQUE; si varios renglones lo dejan vacío, valide en la aplicación.");
                }
                partes.add("    " + restriccion(n, "UNIQUE (" + nombres(u) + ")"));
            }
        }
        if (d.fkDentroDeTabla) {
            for (Foranea f : t.foraneas) {
                partes.add("    " + restriccionForanea(t, f));
            }
        }
        lineas.add(String.join(",\n", partes));
        lineas.add(")" + finDeTabla(t) + d.terminador);
        lineas.addAll(indicesAparte);
        return lineas;
    }

    /** Lo que va despues del parentesis que cierra el CREATE TABLE. */
    private String finDeTabla(Tabla t) {
        String fin = "";
        if (d.comentarios == Comentarios.EN_LINEA && !t.comentario.isEmpty()) {
            String texto = t.comentario.replace("'", "''").replace("\n", " ");
            fin = m == Manejador.HIVE ? " COMMENT '" + texto + "'" : "";
            if (m == Manejador.MYSQL || m == Manejador.MARIADB) {
                return d.finTabla + " COMMENT='" + texto + "'";
            }
        }
        fin += d.finTabla;
        if (d.distribución.equals("greenplum")) {
            fin += t.llavePrimaria.isEmpty() ? " DISTRIBUTED RANDOMLY"
                    : !t.unicas.isEmpty() ? " DISTRIBUTED REPLICATED" : " DISTRIBUTED BY (" + nombres(t.llavePrimaria) + ")";
        } else if (d.distribución.equals("netezza")) {
            fin += t.llavePrimaria.isEmpty() ? " DISTRIBUTE ON RANDOM" : " DISTRIBUTE ON (" + nombres(t.llavePrimaria) + ")";
        }
        return fin;
    }

    /** CONSTRAINT nombre PRIMARY KEY (...), o al reves para Informix. */
    private String restriccion(String n, String cuerpo) {
        if (d.nombreRestriccionAlFinal) {
            return cuerpo + " CONSTRAINT " + nombre(corto(n));
        }
        return "CONSTRAINT " + nombre(corto(n)) + " " + cuerpo + d.sufijoRestriccion;
    }

    private String indiceUnico(Tabla t, String n, List<String> u) {
        switch (d.unicaConNulos) {
            case INDICE_FILTRADO: {
                List<String> condiciones = new ArrayList<>();
                u.forEach(c -> condiciones.add(nombre(c) + " IS NOT NULL"));
                return "CREATE UNIQUE INDEX " + nombre(n) + " ON " + nombre(t.nombre) + " (" + nombres(u) + ") WHERE "
                        + String.join(" AND ", condiciones) + d.terminador;
            }
            case EXCLUDE_NULL_KEYS:
                return "CREATE UNIQUE INDEX " + nombre(n) + " ON " + nombre(t.nombre) + " (" + nombres(u) + ") EXCLUDE NULL KEYS" + d.terminador;
            case WHERE_NOT_NULL:
                return "CREATE UNIQUE WHERE NOT NULL INDEX " + nombre(n) + " ON " + nombre(t.nombre) + " (" + nombres(u) + ")" + d.terminador;
            case INDICE_TERADATA:
                avisos.add(t.nombre + " (" + String.join(", ", u) + "): Teradata exige NOT NULL en una UNIQUE; se creó un índice único secundario, revise cómo trata los NULL.");
                return "CREATE UNIQUE INDEX " + nombre(n) + " (" + nombres(u) + ") ON " + nombre(t.nombre) + d.terminador;
            default:
                return "CREATE UNIQUE INDEX " + nombre(n) + " ON " + nombre(t.nombre) + " (" + nombres(u) + ")" + d.terminador;
        }
    }

    private boolean aceptaNulos(Tabla t, List<String> columnas) {
        for (String n : columnas) {
            Columna c = t.columna(n);
            if (c != null && c.aceptaNulos()) {
                return true;
            }
        }
        return false;
    }

    private String columna(Tabla t, Columna c, boolean identidad) {
        String donde = t.nombre + "." + c.nombre;
        String tipo = tipo(c.tipo, donde);
        String definicion = tipo;
        if (identidad) {
            if (d.identidad.isEmpty()) {
                avisos.add(m.nombre + " no tiene columnas de identidad: el valor de " + donde + " lo asigna una secuencia o la carga.");
            } else if (d.identidad.contains("{t}")) {
                definicion = d.identidad.replace("{t}", tipo);
            } else if (d.identidad.equals("SERIAL") && tipo.equals("BIGINT")) {
                definicion = "BIGSERIAL";
            } else {
                definicion = d.identidad;
            }
        }
        StringBuilder sb = new StringBuilder(nombre(c.nombre)).append(' ').append(definicion);

        String comp = "";
        if (d.complementos) {
            comp = complemento(c.complemento, donde);
            boolean enLlave = t.llavePrimaria.stream().anyMatch(p -> p.equalsIgnoreCase(c.nombre));
            if (enLlave && !comp.toUpperCase().contains("NOT NULL")) {
                comp = (comp + " NOT NULL").trim();
            }
            if (identidad && d.identidadSinNotNull) {
                comp = comp.replaceAll("(?i)\\s*NOT NULL", "").trim();
            }
        }
        if (!comp.isEmpty()) {
            sb.append(' ').append(comp);
        }
        if (d.comentarios == Comentarios.EN_LINEA && !c.comentario.isEmpty()) {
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

    /** CONSTRAINT fk FOREIGN KEY (...) REFERENCES t (...) [ON DELETE ...] — sin ALTER TABLE ni terminador. */
    private String restriccionForanea(Tabla t, Foranea f) {
        String n = f.nombre.isEmpty() ? "fk_" + t.nombre + "_" + String.join("_", f.columnas) : f.nombre;
        String reglas = regla("DELETE", f.alBorrar, t.nombre) + (d.onUpdate ? regla("UPDATE", f.alActualizar, t.nombre) : omitirUpdate(f, t));
        // SQL Server no deja reglas en una FK a la misma tabla ("may cause cycles or multiple cascade paths")
        boolean recursiva = f.tablaDestino.equalsIgnoreCase(t.nombre);
        if (recursiva && !reglas.isEmpty() && (m == Manejador.SQLSERVER || m == Manejador.AZURE)) {
            avisos.add(t.nombre + "." + String.join(", ", f.columnas) + " apunta a su misma tabla: " + m.nombre
                    + " no permite ahí" + reglas + "; se omitió y la aplicación debe hacerlo antes de borrar.");
            reglas = "";
        }
        String cuerpo = "FOREIGN KEY (" + nombres(f.columnas) + ") REFERENCES " + nombre(f.tablaDestino)
                + " (" + nombres(f.columnasDestino) + ")" + reglas;
        return restriccion(n, cuerpo);
    }

    private String omitirUpdate(Foranea f, Tabla t) {
        String a = normalizarRegla(f.alActualizar, "UPDATE");
        if (!a.isEmpty() && !a.equals("NO ACTION") && !a.equals("RESTRICT")) {
            avisos.add(m.nombre + " no tiene ON UPDATE " + a + " (" + t.nombre + "): se omitió.");
        }
        return "";
    }

    /** " ON DELETE CASCADE", o "" si el manejador no la tiene (y se avisa). */
    private String regla(String evento, String texto, String tabla) {
        String a = normalizarRegla(texto, evento);
        if (a.isEmpty() || a.equals("NO ACTION")) {
            return "";
        }
        boolean permitida;
        switch (d.acciones) {
            case TODAS: permitida = true; break;
            case SIN_RESTRICT: permitida = !a.equals("RESTRICT"); break;
            case SOLO_CASCADE: permitida = a.equals("CASCADE") && evento.equals("DELETE"); break;
            default: permitida = false;
        }
        if (permitida) {
            return " ON " + evento + " " + a;
        }
        if (m == Manejador.HIVE || m == Manejador.NETEZZA || m == Manejador.REDSHIFT) {
            return "";      // sus llaves son informativas: la nota de arriba ya lo dice
        }
        if (a.equals("RESTRICT")) {
            avisos.add(m.nombre + " no tiene ON " + evento + " RESTRICT: se omite y queda la regla por omisión, que también impide borrar el padre.");
        } else {
            avisos.add(m.nombre + " no tiene ON " + evento + " " + a + ": se omitió en " + tabla + "; la aplicación debe hacerlo antes de borrar.");
        }
        return "";
    }

    private static String normalizarRegla(String texto, String evento) {
        String a = texto == null ? "" : texto.toUpperCase().trim().replaceAll("\\s+", " ");
        return a.replaceFirst("^ON " + evento + " ", "").trim();
    }

    private List<String> comentarios() {
        List<String> res = new ArrayList<>();
        if (d.comentarios != Comentarios.COMMENT_ON && d.comentarios != Comentarios.PROPIEDAD_EXTENDIDA) {
            return res;
        }
        for (Tabla t : modelo.tablas) {
            if (!t.comentario.isEmpty()) {
                res.add(comentario(t, null, t.comentario));
            }
            for (Columna c : t.columnas) {
                if (!c.comentario.isEmpty()) {
                    res.add(comentario(t, c, c.comentario));
                }
            }
        }
        if (!res.isEmpty()) {
            res.add(0, "-- Diccionario de datos");
        }
        return res;
    }

    private String comentario(Tabla t, Columna c, String texto) {
        String limpio = texto.replace("'", "''").replace("\n", " ");
        if (d.comentarios == Comentarios.PROPIEDAD_EXTENDIDA) {
            String s = "EXEC sp_addextendedproperty N'MS_Description', N'" + limpio + "', N'SCHEMA', N'dbo', N'TABLE', N'" + t.nombre + "'";
            return s + (c == null ? "" : ", N'COLUMN', N'" + c.nombre + "'") + d.terminador;
        }
        if (c == null) {
            return "COMMENT ON TABLE " + nombre(t.nombre) + " IS '" + limpio + "'" + d.terminador;
        }
        return "COMMENT ON COLUMN " + nombre(t.nombre) + "." + nombre(c.nombre) + " IS '" + limpio + "'" + d.terminador;
    }

    // ------------------------------------------------------------------ tipos

    private static final Pattern TIPO = Pattern.compile("^\\s*([A-Za-z_0-9 ]+?)\\s*(\\(([^)]*)\\))?\\s*$");

    private static Clase clase(String base) {
        switch (base) {
            case "INT": case "INTEGER": case "INT4": case "SERIAL": case "MEDIUMINT":
                return Clase.ENTERO;
            case "SMALLINT": case "INT2": case "SMALLSERIAL": case "TINYINT":
                return Clase.ENTERO_CHICO;
            case "BIGINT": case "INT8": case "BIGSERIAL":
                return Clase.ENTERO_GRANDE;
            case "NUMERIC": case "DECIMAL": case "NUMBER": case "DEC":
                return Clase.DECIMAL;
            case "REAL": case "FLOAT": case "FLOAT8": case "DOUBLE": case "DOUBLE PRECISION": case "BINARY_DOUBLE":
                return Clase.FLOTANTE;
            case "VARCHAR": case "CHARACTER VARYING": case "NVARCHAR": case "VARCHAR2": case "NVARCHAR2":
                return Clase.VARCHAR;
            case "CHAR": case "CHARACTER": case "NCHAR": case "BPCHAR":
                return Clase.CHAR;
            case "TEXT": case "CLOB": case "NCLOB": case "NTEXT": case "LONGTEXT": case "MEDIUMTEXT": case "STRING":
                return Clase.TEXTO;
            case "BOOLEAN": case "BOOL": case "BIT":
                return Clase.BOOLEANO;
            case "DATE":
                return Clase.FECHA;
            case "TIME": case "TIME WITHOUT TIME ZONE":
                return Clase.HORA;
            case "TIMESTAMP": case "DATETIME": case "DATETIME2": case "TIMESTAMPTZ": case "SMALLDATETIME":
            case "TIMESTAMP WITHOUT TIME ZONE": case "TIMESTAMP WITH TIME ZONE":
                return Clase.FECHA_HORA;
            case "UUID": case "UNIQUEIDENTIFIER": case "GUID":
                return Clase.UUID;
            case "JSON": case "JSONB":
                return Clase.JSON;
            default:
                return null;
        }
    }

    String tipo(String generico, String donde) {
        if (generico == null || generico.trim().isEmpty()) {
            avisos.add(donde + " no tiene tipo; se puso VARCHAR(100).");
            generico = "VARCHAR(100)";
        }
        Matcher x = TIPO.matcher(generico);
        if (!x.matches()) {
            return generico.trim();
        }
        String base = x.group(1).trim().toUpperCase().replaceAll("\\s+", " ");
        String args = x.group(3) == null ? null : x.group(3).trim().replaceAll("\\s+", "");
        Clase k = clase(base);
        if (args != null && args.equalsIgnoreCase("MAX")) {      // NVARCHAR(MAX) es un texto largo
            k = k == null ? null : Clase.TEXTO;
            args = null;
        } else if (args != null) {                               // VARCHAR2(36 CHAR) -> 36
            args = args.replaceAll("[^0-9,]", "");
            args = args.isEmpty() ? null : args;
        }
        if (k == null) {
            avisos.add(donde + ": el tipo " + generico.trim() + " se dejó tal cual (no es de los genéricos).");
            return generico.trim();
        }
        if (args == null && k == Clase.VARCHAR) {
            args = "255";
        }
        if (args == null && k == Clase.CHAR) {
            args = "1";
        }
        String plantilla = d.tipos[k.ordinal()];
        String r;
        if (!plantilla.contains("%s")) {
            r = plantilla;
        } else if (args == null) {
            r = plantilla.replace("(%s)", "");
        } else {
            r = plantilla.replace("%s", args);
        }

        // Ajustes por largo o por tipos que el manejador no tiene
        int largo = args == null ? 0 : entero(args);
        if (k == Clase.VARCHAR && m == Manejador.ACCESS && largo > 255) {
            r = "LONGTEXT";
        }
        if (k == Clase.VARCHAR && m == Manejador.INFORMIX && largo > 255) {
            r = "LVARCHAR(" + largo + ")";
        }
        if (k == Clase.HORA && (m == Manejador.ORACLE || m == Manejador.HIVE || m == Manejador.ACCESS)) {
            avisos.add(donde + ": " + m.nombre + " no tiene tipo de solo hora; se usó " + r + ".");
        }
        if (k == Clase.BOOLEANO && (r.startsWith("NUMBER") || r.equals("SMALLINT") || r.equals("BYTEINT"))) {
            avisos.add(m.nombre + " no tiene BOOLEAN: los sí/no se guardan como " + r + " (1 = sí, 0 = no).");
        }
        if (k == Clase.UUID && (r.startsWith("CHAR") || r.startsWith("VARCHAR") || r.startsWith("NVARCHAR") || r.equals("TEXT") || r.equals("STRING"))) {
            avisos.add(m.nombre + " no tiene tipo UUID: se guarda como texto de 36 caracteres.");
        }
        return r;
    }

    private static int entero(String args) {
        try {
            return Integer.parseInt(args.split(",")[0].trim());
        } catch (NumberFormatException e) {
            return 0;
        }
    }

    // ------------------------------------------------------------- complementos

    /** Traduce NOT NULL / DEFAULT / CHECK escritos para PostgreSQL al dialecto pedido. */
    String complemento(String comp, String donde) {
        if (comp == null || comp.isEmpty()) {
            return "";
        }
        // 1. Muchos manejadores (Oracle, Firebird, Informix, ASE) exigen DEFAULT antes de NOT NULL.
        String c = defaultAntesDeNotNull(comp);
        // 2. CHECK que el manejador no entiende
        if (!d.checks) {
            c = quitarChecks(c, donde, true);
        } else if (!d.checksDePostgres) {
            c = quitarChecks(c, donde, false);
        }
        // 3. Funciones de fecha y valores logicos
        c = c.replaceAll("(?i)now\\(\\)|\\bCURRENT_TIMESTAMP\\b", Matcher.quoteReplacement(d.ahora))
                .replaceAll("(?i)\\bcurrent_date\\b", Matcher.quoteReplacement(d.hoy))
                .replaceAll("(?i)(DEFAULT\\s+)TRUE\\b", "$1" + Matcher.quoteReplacement(d.verdadero))
                .replaceAll("(?i)(DEFAULT\\s+)FALSE\\b", "$1" + Matcher.quoteReplacement(d.falso));
        return c.replaceAll("\\s+", " ").trim();
    }

    private static String defaultAntesDeNotNull(String c) {
        Matcher x = Pattern.compile("(?i)(NOT NULL)\\s+(DEFAULT\\s+('(?:[^']|'')*'|\\S+))").matcher(c);
        return x.find() ? x.replaceFirst(Matcher.quoteReplacement(x.group(2)) + " " + x.group(1)) : c;
    }

    /** Quita los CHECK (...): todos, o solo los que usan operadores propios de PostgreSQL. */
    private String quitarChecks(String c, String donde, boolean todos) {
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
            if (todos) {
                avisos.add(donde + ": " + m.nombre + " no tiene CHECK; se quitó " + check + " (valídelo en la aplicación).");
            } else if (check.contains("~") || check.contains("::") || check.toUpperCase().contains("ILIKE")) {
                avisos.add(donde + ": se quitó " + check + " (usa operadores propios de PostgreSQL).");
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
        return d.abre + n + d.cierra;
    }

    private String nombres(List<String> l) {
        List<String> r = new ArrayList<>();
        l.forEach(x -> r.add(nombre(x)));
        return String.join(", ", r);
    }

    /** Recorta el nombre de una restriccion al largo maximo del manejador (Firebird 31, PostgreSQL 63...). */
    private String corto(String n) {
        return n.length() <= d.largoNombre ? n : n.substring(0, d.largoNombre);
    }
}
