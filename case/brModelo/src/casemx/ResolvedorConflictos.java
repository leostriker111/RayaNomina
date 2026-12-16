/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Despues de la conversion automatica conceptual -> logico, deja el modelo relacional
 * "como lo escribiria una persona". Cada arreglo se anota para el informe.
 *
 *   C1. Nombres de tabla en minusculas (empleado, no EMPLEADO): asi no hay que entrecomillarlos.
 *   C2. Llaves foraneas con nombre limpio: area -> id_area. Si hay DOS relaciones hacia la misma
 *       tabla (captura y revisa hacia usuario), cada una lleva el nombre de su relacion:
 *       id_usuario_captura, id_usuario_revisa.
 *   C3. Tabla que salio sin llave primaria (una entidad asociativa N:M): su llave es la
 *       combinacion de sus llaves foraneas OBLIGATORIAS (las opcionales no pueden ser llave).
 *   C4. Columnas que no aceptan nulos: los atributos que no son opcionales en el conceptual y
 *       las FK de relaciones obligatorias llevan NOT NULL.
 *   C5. Nada se borra en cascada (en nomina el historial es evidencia legal): CASCADE -> RESTRICT.
 *   C6. Orden de columnas: llave primaria, datos propios, llaves foraneas.
 */
package casemx;

import desenho.preAnyDiagrama.PreEntidade;
import diagramas.conceitual.Atributo;
import diagramas.conceitual.DiagramaConceitual;
import diagramas.logico.Campo;
import diagramas.logico.Constraint;
import diagramas.logico.DiagramaLogico;
import diagramas.logico.Tabela;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

public class ResolvedorConflictos {

    public final List<String> arreglos = new ArrayList<>();

    public void resolver(DiagramaConceitual conceptual, DiagramaLogico logico) {
        Map<String, Boolean> opcionales = opcionalesDelConceptual(conceptual);
        orden = ordenDelConceptual(conceptual);
        for (Tabela t : logico.getListaDeTabelas()) {
            String antes = t.getTexto();
            String nuevo = nombreDeTabla(antes);
            if (!nuevo.equals(antes)) {
                t.setTexto(nuevo);
                arreglos.add("C1 tabla " + antes + " -> " + nuevo);
            }
        }
        for (Tabela t : logico.getListaDeTabelas()) {
            nombresDeForaneas(t);
            llavePrimariaFaltante(t);
            nulos(t, opcionales);
            sinCascada(t);
            ordenarColumnas(t);
        }
        logico.DoMuda(null);
        logico.repaint();
    }

    /**
     * DESGLOSE_desglosa (entidad asociativa) -> desglose; PUESTO_PRESTACION_otorga -> puesto_prestacion;
     * EMPLEADO -> empleado. La parte en MAYUSCULAS (que puede llevar "_") es el nombre de la
     * entidad asociativa; lo que sigue, sin mayusculas, es el verbo de su relacion interna.
     */
    private static String nombreDeTabla(String n) {
        String s = n.trim();
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("^([A-Z0-9_]+?)_([^A-Z]+)$").matcher(s);
        if (m.matches()) {
            s = m.group(1);
        }
        return s.toLowerCase();
    }

    private void nombresDeForaneas(Tabela t) {
        List<Constraint> fks = t.getConstraints().stream().filter(c -> c.getTipo() == Constraint.CONSTRAINT_TIPO.tpFK)
                .collect(Collectors.toList());
        for (Constraint fk : fks) {
            Tabela destino = fk.getTabelaDeOrigem();
            if (destino == null) {
                continue;
            }
            long haciaLaMisma = fks.stream().filter(o -> o.getTabelaDeOrigem() == destino).count();
            for (int i = 0; i < fk.getCamposDeDestino().size(); i++) {
                Campo local = fk.getCamposDeDestino().get(i);
                Campo remoto = i < fk.getCamposDeOrigem().size() ? fk.getCamposDeOrigem().get(i) : null;
                if (local == null || remoto == null || local.getTexto().startsWith("id_" ) && destino == t) {
                    continue;                       // la recursiva ya trae su nombre (id_jefe)
                }
                String viejo = local.getTexto();
                String base = remoto.getTexto().toLowerCase();
                if (!base.startsWith("id_")) {
                    base = base + "_" + destino.getTexto().toLowerCase();   // clave -> clave_concepto
                }
                String relacion = "";
                int dos = viejo.indexOf("__");
                if (dos > 0) {
                    relacion = viejo.substring(0, dos).toLowerCase();
                }
                String nuevo = (haciaLaMisma > 1 && !relacion.isEmpty()) ? base + "_" + relacion : base;
                if (destino == t && !viejo.startsWith("id_")) {
                    nuevo = base + "_" + (relacion.isEmpty() ? "padre" : relacion);
                }
                if (!nuevo.equals(viejo)) {
                    local.setTexto(nuevo);
                    arreglos.add("C2 " + t.getTexto() + "." + viejo + " -> " + nuevo
                            + (haciaLaMisma > 1 ? " (hay " + haciaLaMisma + " relaciones hacia " + destino.getTexto() + ")" : ""));
                }
            }
        }
    }

    private void llavePrimariaFaltante(Tabela t) {
        boolean tienePk = t.getConstraints().stream().anyMatch(c -> c.getTipo() == Constraint.CONSTRAINT_TIPO.tpPK);
        if (tienePk) {
            return;
        }
        List<Campo> llave = new ArrayList<>();
        for (Constraint fk : t.getConstraints()) {
            if (fk.getTipo() != Constraint.CONSTRAINT_TIPO.tpFK || fk.getDdlOnDelete().toUpperCase().contains("SET NULL")) {
                continue;
            }
            fk.getCamposDeDestino().stream().filter(c -> c != null).forEach(llave::add);
        }
        if (llave.size() < 2) {
            return;
        }
        for (Campo c : llave) {
            c.setKey(true);
            t.direct_ProcesseIrKey(c);
        }
        arreglos.add("C3 " + t.getTexto() + " no tenia llave primaria: se uso (" + llave.stream().map(Campo::getTexto)
                .collect(Collectors.joining(", ")) + "), sus llaves foraneas obligatorias");
    }

    private void nulos(Tabela t, Map<String, Boolean> opcionales) {
        List<String> puestos = new ArrayList<>();
        for (Campo c : t.getCampos()) {
            if (c.isKey() || c.getComplemento().toUpperCase().contains("NULL")) {
                continue;
            }
            Boolean opcional = null;
            if (c.isFkey()) {
                for (Constraint fk : t.getConstraints()) {
                    if (fk.getTipo() == Constraint.CONSTRAINT_TIPO.tpFK && fk.getCamposDeDestino().contains(c)) {
                        // una autorrelacion siempre es opcional: el primer jefe no tiene jefe
                        opcional = fk.getDdlOnDelete().toUpperCase().contains("SET NULL") || fk.getTabelaDeOrigem() == t;
                    }
                }
            } else {
                opcional = opcionales.get(t.getTexto().toLowerCase() + "." + c.getTexto().toLowerCase());
            }
            if (Boolean.FALSE.equals(opcional)) {
                c.setComplemento(("NOT NULL " + c.getComplemento()).trim());
                puestos.add(c.getTexto());
            }
        }
        if (!puestos.isEmpty()) {
            arreglos.add("C4 " + t.getTexto() + ": NOT NULL en " + String.join(", ", puestos));
        }
    }

    private void sinCascada(Tabela t) {
        for (Constraint fk : t.getConstraints()) {
            if (fk.getTipo() == Constraint.CONSTRAINT_TIPO.tpFK && fk.getDdlOnDelete().toUpperCase().contains("CASCADE")) {
                fk.setDdlOnDelete("RESTRICT");
                arreglos.add("C5 " + t.getTexto() + " -> " + (fk.getTabelaDeOrigem() == null ? "?" : fk.getTabelaDeOrigem().getTexto())
                        + ": ON DELETE CASCADE cambiado a RESTRICT (el historial no se borra)");
            }
        }
    }

    private Map<String, Integer> orden = new HashMap<>();

    private void ordenarColumnas(Tabela t) {
        ArrayList<Campo> campos = t.getCampos();
        List<Campo> ordenados = new ArrayList<>();
        // llave: primero las id_*, despues las demas (id_recibo, clave_concepto)
        campos.stream().filter(c -> c.isKey() && c.getTexto().startsWith("id_")).forEach(ordenados::add);
        campos.stream().filter(c -> c.isKey() && !c.getTexto().startsWith("id_")).forEach(ordenados::add);
        // datos propios: en el mismo orden en que se dibujaron en el conceptual (de arriba abajo)
        String tb = t.getTexto().toLowerCase();
        campos.stream().filter(c -> !c.isKey() && !c.isFkey())
                .sorted((a, b) -> Integer.compare(orden.getOrDefault(tb + "." + a.getTexto().toLowerCase(), 9999),
                        orden.getOrDefault(tb + "." + b.getTexto().toLowerCase(), 9999)))
                .forEach(ordenados::add);
        campos.stream().filter(c -> !c.isKey() && c.isFkey()).forEach(ordenados::add);
        if (!ordenados.equals(campos)) {
            campos.clear();
            campos.addAll(ordenados);
            arreglos.add("C6 " + t.getTexto() + ": columnas en orden llave / datos / llaves foraneas");
        }
    }

    /** "entidad.atributo" -> posicion vertical del atributo en el dibujo. */
    private static Map<String, Integer> ordenDelConceptual(DiagramaConceitual c) {
        Map<String, Integer> res = new HashMap<>();
        if (c == null) {
            return res;
        }
        c.getListaDeItens().stream().filter(o -> o instanceof PreEntidade).map(o -> (PreEntidade) o).forEach(ent -> {
            String e = nombreDeTabla(ent.getTexto());
            ent.getListaDeFormasLigadas().stream().filter(f -> f instanceof Atributo).map(f -> (Atributo) f)
                    .forEach(a -> {
                        res.put(e + "." + a.getTexto().trim().toLowerCase(), a.getTop());
                        // partes de un atributo COMPUESTO (nombre -> nombres, primer_apellido...)
                        a.getAtributos().forEach(h -> res.put(e + "." + h.getTexto().trim().toLowerCase(), h.getTop()));
                    });
        });
        return res;
    }

    /** "entidad.atributo" -> true si el atributo es opcional (cardinalidad minima 0). */
    private static Map<String, Boolean> opcionalesDelConceptual(DiagramaConceitual c) {
        Map<String, Boolean> res = new HashMap<>();
        if (c == null) {
            return res;
        }
        c.getListaDeItens().stream().filter(o -> o instanceof PreEntidade).map(o -> (PreEntidade) o).forEach(ent -> {
            String e = nombreDeTabla(ent.getTexto());
            ent.getListaDeFormasLigadas().stream().filter(f -> f instanceof Atributo).map(f -> (Atributo) f).forEach(a -> {
                res.put(e + "." + a.getTexto().trim().toLowerCase(), a.getCardMinima() == 0);
                // una parte de un compuesto es opcional si ella lo es o si todo el compuesto lo es
                a.getAtributos().forEach(h -> res.put(e + "." + h.getTexto().trim().toLowerCase(),
                        h.getCardMinima() == 0 || a.getCardMinima() == 0));
            });
        });
        return res;
    }
}
