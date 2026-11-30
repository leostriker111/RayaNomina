"""
Arma escolar/04_Diagramas_ER_y_relacional.pdf: una portada y cada diagrama en su PROPIA página, del
tamaño del dibujo y en vectores (se amplía en el lector sin pixelarse), con marcadores.

    python herramientas/diagramas.py          (primero: dibuja los diagramas desde la base)
    python herramientas/pdf_diagramas.py
"""
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import landscape, LETTER
from reportlab.pdfgen import canvas

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "diagramas" / "datos"
SALIDA = RAIZ / "escolar" / "04_Diagramas_ER_y_relacional.pdf"
PAGINAS = [("Modelo entidad-relación (conceptual)", DATOS / "ER_conceptual.pdf",
            "Entidades con sus atributos (subrayado = identificador) y cada relación con su verbo."),
           ("Modelo relacional (PostgreSQL)", DATOS / "relacional.pdf",
            "Tablas con columnas, tipos y llaves: PK primaria, FK foránea, UQ única, NN no acepta nulos.")]


def portada(ruta):
    c = canvas.Canvas(str(ruta), pagesize=landscape(LETTER))
    ancho, alto = landscape(LETTER)
    c.setFont("Helvetica-Bold", 28)
    c.drawString(60, alto - 170, "Diagramas del modelo de datos de Raya 2.0")
    c.setFont("Helvetica", 14)
    c.setFillGray(0.35)
    c.drawString(60, alto - 200, "Notación pata de gallo · dibujados desde la base raya · vectoriales: amplíe sin perder nitidez")
    y = alto - 270
    for i, (titulo, _, nota) in enumerate(PAGINAS, start=2):
        c.setFillGray(0)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(60, y, f"Página {i}. {titulo}")
        c.setFont("Helvetica", 11)
        c.setFillGray(0.35)
        c.drawString(60, y - 18, nota)
        y -= 55
    c.setFont("Helvetica", 11)
    c.drawString(60, 110, "Cómo leer la pata de gallo:  ||  exactamente uno     o|  cero o uno     o<  cero o muchos     |<  uno o muchos")
    c.drawString(60, 90, "El verbo de cada línea se lee del lado de la raya hacia el lado de la pata: «un área agrupa empleados».")
    c.drawString(60, 50, "4NV40 Administración de Bases de Datos · UPIICSA-IPN · diciembre de 2026")
    c.showPage()
    c.save()


def main():
    tmp = RAIZ / "diagramas" / "datos" / "_portada.pdf"
    portada(tmp)
    salida = PdfWriter()
    salida.append(str(tmp))
    salida.add_outline_item(title="Portada", page_number=0)
    for titulo, ruta, _ in PAGINAS:
        salida.append(str(ruta))
        salida.add_outline_item(title=titulo, page_number=len(salida.pages) - 1)
    salida.add_metadata({"/Title": "Diagramas del modelo de datos de Raya 2.0"})
    with open(SALIDA, "wb") as f:
        salida.write(f)
    tmp.unlink()
    print(f"{SALIDA.name}: {len(PdfReader(str(SALIDA)).pages)} páginas")


if __name__ == "__main__":
    main()
