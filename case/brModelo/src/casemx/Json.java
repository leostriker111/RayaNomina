/*
 * brModelo - edicion CASE (Raya). GPL-3.0.
 * JSON minimo para el puerto de control (sin bibliotecas externas).
 */
package casemx;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class Json {

    public static String cadena(String s) {
        if (s == null) {
            return "null";
        }
        StringBuilder sb = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            switch (c) {
                case '"': sb.append("\\\""); break;
                case '\\': sb.append("\\\\"); break;
                case '\n': sb.append("\\n"); break;
                case '\r': sb.append("\\r"); break;
                case '\t': sb.append("\\t"); break;
                default:
                    if (c < 0x20) {
                        sb.append(String.format("\\u%04x", (int) c));
                    } else {
                        sb.append(c);
                    }
            }
        }
        return sb.append('"').toString();
    }

    public static String lista(List<String> l) {
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < l.size(); i++) {
            if (i > 0) {
                sb.append(',');
            }
            sb.append(cadena(l.get(i)));
        }
        return sb.append(']').toString();
    }

    public static String objeto(Map<String, String> valoresYaEnJson) {
        StringBuilder sb = new StringBuilder("{");
        boolean primero = true;
        for (Map.Entry<String, String> e : valoresYaEnJson.entrySet()) {
            if (!primero) {
                sb.append(',');
            }
            primero = false;
            sb.append(cadena(e.getKey())).append(':').append(e.getValue());
        }
        return sb.append('}').toString();
    }

    /** Lee un objeto JSON plano {"a":"x","b":2} (solo cadenas y numeros; suficiente para el puerto). */
    public static Map<String, String> leerPlano(String json) {
        Map<String, String> res = new LinkedHashMap<>();
        if (json == null) {
            return res;
        }
        String s = json.trim();
        if (s.startsWith("{")) {
            s = s.substring(1);
        }
        if (s.endsWith("}")) {
            s = s.substring(0, s.length() - 1);
        }
        int i = 0;
        while (i < s.length()) {
            int a = s.indexOf('"', i);
            if (a < 0) {
                break;
            }
            int b = finCadena(s, a + 1);
            String llave = desescapar(s.substring(a + 1, b));
            int dos = s.indexOf(':', b);
            int v = dos + 1;
            while (v < s.length() && Character.isWhitespace(s.charAt(v))) {
                v++;
            }
            String valor;
            if (v < s.length() && s.charAt(v) == '"') {
                int fin = finCadena(s, v + 1);
                valor = desescapar(s.substring(v + 1, fin));
                i = fin + 1;
            } else {
                int fin = v;
                while (fin < s.length() && s.charAt(fin) != ',') {
                    fin++;
                }
                valor = s.substring(v, fin).trim();
                i = fin;
            }
            res.put(llave, valor);
            int coma = s.indexOf(',', i);
            if (coma < 0) {
                break;
            }
            i = coma + 1;
        }
        return res;
    }

    private static int finCadena(String s, int desde) {
        int i = desde;
        while (i < s.length()) {
            char c = s.charAt(i);
            if (c == '\\') {
                i += 2;
                continue;
            }
            if (c == '"') {
                return i;
            }
            i++;
        }
        return s.length();
    }

    private static String desescapar(String s) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '\\' && i + 1 < s.length()) {
                char n = s.charAt(++i);
                switch (n) {
                    case 'n': sb.append('\n'); break;
                    case 't': sb.append('\t'); break;
                    case 'r': sb.append('\r'); break;
                    case 'u':
                        sb.append((char) Integer.parseInt(s.substring(i + 1, i + 5), 16));
                        i += 4;
                        break;
                    default: sb.append(n);
                }
            } else {
                sb.append(c);
            }
        }
        return sb.toString();
    }
}
