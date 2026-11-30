/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Las acciones nuevas en un solo lugar. Las usan los menus (Comandos) y el puerto de
 * control (ServidorCase -> MCP), para que hagan exactamente lo mismo.
 */
package casemx;

import controlador.Diagrama;
import controlador.Editor;
import controlador.conversor.conversorConceitualParaLogico;
import controlador.editores.MostradorDeCodigo;
import diagramas.conceitual.DiagramaConceitual;
import diagramas.logico.DiagramaLogico;
import java.awt.Frame;
import java.util.ArrayList;
import java.util.List;
import principal.Aplicacao;

public class Acciones {

    public static Editor editor() {
        return Aplicacao.fmPrincipal.getEditor();
    }

    public static Diagrama actual() {
        return editor().diagramaAtual;
    }

    /** El logico abierto; si el actual es conceptual, busca un logico entre los abiertos. */
    public static DiagramaLogico logico() {
        Diagrama d = actual();
        if (d instanceof DiagramaLogico) {
            return (DiagramaLogico) d;
        }
        for (Diagrama x : editor().getDiagramas()) {
            if (x instanceof DiagramaLogico) {
                return (DiagramaLogico) x;
            }
        }
        return null;
    }

    public static String sql(DiagramaLogico d, GeneradorSQL.Manejador m) {
        return new GeneradorSQL(ModeloLogico.desde(d), m).generar();
    }

    public static String nosql(DiagramaLogico d) {
        return new GeneradorNoSQL(ModeloLogico.desde(d)).generar();
    }

    public static String python(DiagramaLogico d) {
        return new GeneradorCodigoApp(ModeloLogico.desde(d)).python();
    }

    public static String diccionario(DiagramaLogico d) {
        return new GeneradorCodigoApp(ModeloLogico.desde(d)).diccionario();
    }

    public static ValidadorModelo validar(DiagramaLogico d) {
        return new ValidadorModelo(ModeloLogico.desde(d));
    }

    /**
     * Conceptual -> logico sin preguntas: cada conflicto (N:M, 1:1, atributos multivalorados,
     * especializaciones, relaciones recursivas) se resuelve con la opcion recomendada y se anota.
     */
    public static List<String> convertirAutomatico(DiagramaConceitual c, boolean silencioso) {
        conversorConceitualParaLogico conv = new conversorConceitualParaLogico();
        conv.silencioso = silencioso;
        c.getEditor().AddAsAtual(Diagrama.TipoDeDiagrama.tpLogico.name());
        DiagramaLogico destino = (DiagramaLogico) c.getEditor().diagramaAtual;
        boolean ok = conv.convertirAutomatico(c, destino);
        List<String> res = new ArrayList<>(conv.decisiones);
        res.addAll(conv.Opcoes.Erros);
        if (ok) {
            destino.SetNome(c.getNomeFormatado().replace("conceptual", "").replaceAll("_+$", "") + "_logico");
            ResolvedorConflictos r = new ResolvedorConflictos();
            r.resolver(c, destino);
            r.arreglos.forEach(a -> res.add("Conflicto resuelto " + a));
        }
        if (!ok) {
            res.add("La conversion se detuvo: revise el modelo conceptual.");
        }
        return res;
    }

    /** Ventana de codigo de brModelo (copiar / guardar) con un titulo propio. */
    public static void mostrar(String titulo, String texto) {
        MostradorDeCodigo m = new MostradorDeCodigo((Frame) Aplicacao.fmPrincipal, true);
        m.setLocationRelativeTo(Aplicacao.fmPrincipal);
        m.setTitle(titulo);
        m.setTexto(texto);
        m.setVisible(true);
    }

    public static String informeDeConversion(List<String> decisiones) {
        StringBuilder sb = new StringBuilder("Conversion automatica del modelo conceptual al logico\n");
        sb.append("=====================================================\n\n");
        sb.append("Cada pregunta del asistente se contesto con la opcion recomendada (reglas de Heuser).\n");
        sb.append("Si alguna no le convence, use 'Convertir para logico' y elijala a mano.\n\n");
        int i = 1;
        for (String d : decisiones) {
            sb.append(i++).append(". ").append(d).append("\n");
        }
        if (decisiones.isEmpty()) {
            sb.append("No hubo conflictos que resolver.\n");
        }
        return sb.toString();
    }
}
