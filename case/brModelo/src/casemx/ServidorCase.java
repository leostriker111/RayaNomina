/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 *
 * Puerto de control local: deja que otro programa (el servidor MCP de mcp/brmodelo_mcp.py,
 * es decir, Claude) maneje brModelo. Solo escucha en 127.0.0.1: nadie de fuera de la
 * computadora puede conectarse.
 *
 *   GET  /estado                      que diagramas estan abiertos
 *   POST /abrir      {"ruta": ...}    abre un .brM3 o .xml
 *   GET  /modelo                      el modelo logico en JSON
 *   POST /convertir                   conceptual -> logico automatico (regresa las decisiones)
 *   GET  /validar                     revision del modelo logico
 *   GET  /sql?manejador=postgresql    DDL (postgresql | sqlserver | mysql | oracle)
 *   GET  /nosql                       modelo de documentos para MongoDB
 *   GET  /python                      clases y consultas en Python
 *   GET  /diccionario                 diccionario de datos en Markdown
 *   POST /imagen     {"ruta": ...}    guarda el diagrama actual como PNG
 *   POST /guardar    {"ruta": ...}    guarda el diagrama actual (.brM3)
 *   POST /cambiar    {"tipo": "conceitual"|"logico"}   pone al frente ese diagrama
 */
package casemx;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import controlador.Diagrama;
import diagramas.conceitual.DiagramaConceitual;
import diagramas.logico.DiagramaLogico;
import java.io.File;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReference;
import javax.imageio.ImageIO;
import javax.swing.SwingUtilities;

public class ServidorCase {

    public static final int PUERTO = 47800;
    private static HttpServer servidor;

    /** Se llama al arrancar brModelo. Si el puerto esta ocupado, brModelo sigue normal. */
    public static void iniciar() {
        try {
            servidor = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), PUERTO), 0);
            servidor.createContext("/", ServidorCase::atender);
            servidor.setExecutor(null);
            servidor.start();
        } catch (IOException e) {
            util.BrLogger.Logger("CASE_PUERTO", "No se pudo abrir el puerto " + PUERTO + ": " + e.getMessage());
        }
    }

    private interface Tarea {
        String hacer() throws Exception;
    }

    /** Todo lo que toca la ventana corre en el hilo de Swing (si no, Swing se corrompe). */
    private static String enSwing(Tarea t) throws Exception {
        AtomicReference<String> res = new AtomicReference<>();
        AtomicReference<Exception> err = new AtomicReference<>();
        SwingUtilities.invokeAndWait(() -> {
            try {
                res.set(t.hacer());
            } catch (Exception e) {
                err.set(e);
            }
        });
        if (err.get() != null) {
            throw err.get();
        }
        return res.get();
    }

    private static void atender(HttpExchange ex) throws IOException {
        String ruta = ex.getRequestURI().getPath();
        Map<String, String> q = consulta(ex.getRequestURI().getRawQuery());
        Map<String, String> cuerpo = Json.leerPlano(new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
        int codigo = 200;
        String json;
        try {
            json = enSwing(() -> despachar(ruta, q, cuerpo));
        } catch (Exception e) {
            codigo = 400;
            json = "{\"error\":" + Json.cadena(e.getClass().getSimpleName() + ": " + e.getMessage()) + "}";
        }
        byte[] bytes = json.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        ex.sendResponseHeaders(codigo, bytes.length);
        try (OutputStream os = ex.getResponseBody()) {
            os.write(bytes);
        }
    }

    private static String despachar(String ruta, Map<String, String> q, Map<String, String> c) throws Exception {
        switch (ruta) {
            case "/estado":
                return estado();
            case "/abrir": {
                File f = new File(requerido(c, "ruta"));
                if (!f.exists()) {
                    throw new IllegalArgumentException("No existe " + f);
                }
                // Por el puerto no se pregunta nada: lo abierto se cierra sin guardar y se abre el archivo.
                java.util.List<Diagrama> viejos = new java.util.ArrayList<>(Acciones.editor().getDiagramas());
                for (Diagrama d : viejos) {
                    d.setMudou(false);
                    d.setArquivo("");
                }
                Acciones.editor().AbrirDiagramaFromFile(f);
                for (Diagrama d : viejos) {
                    int i = Acciones.editor().getDiagramas().indexOf(d);
                    if (i >= 0 && d != Acciones.actual()) {
                        Acciones.editor().FechaDiagrama(i);
                    }
                }
                return estado();
            }
            case "/cambiar": {
                String tipo = requerido(c, "tipo").toLowerCase();
                for (Diagrama d : Acciones.editor().getDiagramas()) {
                    boolean es = tipo.startsWith("con") ? d instanceof DiagramaConceitual : d instanceof DiagramaLogico;
                    if (es) {
                        Acciones.editor().diagramaAtual = d;
                        Acciones.editor().prepareDiagramaAtual();
                        return estado();
                    }
                }
                throw new IllegalArgumentException("No hay un diagrama " + tipo + " abierto");
            }
            case "/convertir": {
                if (!(Acciones.actual() instanceof DiagramaConceitual)) {
                    throw new IllegalStateException("El diagrama actual no es conceptual. Abra o cambie al conceptual primero.");
                }
                List<String> decisiones = Acciones.convertirAutomatico((DiagramaConceitual) Acciones.actual(), true);
                return "{\"decisiones\":" + Json.lista(decisiones) + ",\"modelo\":" + ModeloLogico.desde(logicoObligatorio()).aJson() + "}";
            }
            case "/modelo":
                return ModeloLogico.desde(logicoObligatorio()).aJson();
            case "/validar":
                return Acciones.validar(logicoObligatorio()).aJson();
            case "/sql":
                return texto(Acciones.sql(logicoObligatorio(), GeneradorSQL.Manejador.de(q.getOrDefault("manejador", "postgresql"))));
            case "/nosql":
                return texto(Acciones.nosql(logicoObligatorio()));
            case "/python":
                return texto(Acciones.python(logicoObligatorio()));
            case "/diccionario":
                return texto(Acciones.diccionario(logicoObligatorio()));
            case "/imagen": {
                File f = new File(requerido(c, "ruta"));
                ImageIO.write(util.ImageGenerate.geraImagem(Acciones.actual()), "png", f);
                return "{\"guardado\":" + Json.cadena(f.getAbsolutePath()) + "}";
            }
            case "/guardar": {
                String r = requerido(c, "ruta");
                boolean ok = Acciones.actual().Salvar(r);
                return "{\"guardado\":" + ok + ",\"ruta\":" + Json.cadena(r) + "}";
            }
            default:
                throw new IllegalArgumentException("Ruta desconocida: " + ruta);
        }
    }

    private static DiagramaLogico logicoObligatorio() {
        DiagramaLogico d = Acciones.logico();
        if (d == null) {
            throw new IllegalStateException("No hay un modelo logico abierto. Use /convertir desde el conceptual.");
        }
        return d;
    }

    private static String estado() {
        StringBuilder sb = new StringBuilder("{\"version\":\"brModelo ").append(principal.Aplicacao.VERSAO_A).append('.')
                .append(principal.Aplicacao.VERSAO_B).append('.').append(principal.Aplicacao.VERSAO_C)
                .append(" edicion CASE\",\"actual\":").append(Json.cadena(Acciones.actual().getNomeFormatado()))
                .append(",\"diagramas\":[");
        boolean primero = true;
        for (Diagrama d : Acciones.editor().getDiagramas()) {
            if (!primero) {
                sb.append(',');
            }
            primero = false;
            Map<String, String> m = new LinkedHashMap<>();
            m.put("nombre", Json.cadena(d.getNomeFormatado()));
            m.put("tipo", Json.cadena(d.getTipo().name()));
            m.put("archivo", Json.cadena(d.getArquivo()));
            m.put("actual", String.valueOf(d == Acciones.actual()));
            sb.append(Json.objeto(m));
        }
        return sb.append("]}").toString();
    }

    private static String texto(String t) {
        return "{\"texto\":" + Json.cadena(t) + "}";
    }

    private static String requerido(Map<String, String> c, String llave) {
        String v = c.get(llave);
        if (v == null || v.isEmpty()) {
            throw new IllegalArgumentException("Falta \"" + llave + "\"");
        }
        return v;
    }

    private static Map<String, String> consulta(String raw) {
        Map<String, String> m = new LinkedHashMap<>();
        if (raw == null) {
            return m;
        }
        for (String par : raw.split("&")) {
            int i = par.indexOf('=');
            if (i > 0) {
                m.put(URLDecoder.decode(par.substring(0, i), StandardCharsets.UTF_8), URLDecoder.decode(par.substring(i + 1), StandardCharsets.UTF_8));
            }
        }
        return m;
    }
}
