"""
Convierte profesional/marca/raya_icono.svg en app/recursos/raya.ico (el ícono de la
ventana, del ejecutable y del instalador).

    python herramientas/hacer_icono.py

Un .ico de Windows guarda VARIAS imágenes del mismo dibujo, una por tamaño (16, 24,
32, 48, 64, 128 y 256 píxeles): el explorador escoge la que le toca a cada vista. Se
dibuja cada tamaño desde el SVG con Inkscape (no se encoge una sola imagen grande),
para que a 16 px las líneas sigan nítidas.
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
SVG = RAIZ / "profesional" / "marca" / "raya_icono.svg"
DESTINO = RAIZ / "app" / "recursos" / "raya.ico"
INKSCAPE = r"C:\Users\Leonardo\Tools\apps\inkscape\inkscape\bin\inkscape.com"
TAMANOS = [16, 24, 32, 48, 64, 128, 256]


def main():
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as carpeta:
        imagenes = []
        for lado in TAMANOS:
            png = Path(carpeta) / f"icono_{lado}.png"
            subprocess.run([INKSCAPE, str(SVG), "--export-type=png", f"--export-width={lado}",
                            f"--export-height={lado}", f"--export-filename={png}"], check=True, capture_output=True)
            imagenes.append(Image.open(png).convert("RGBA"))
        imagenes[-1].save(DESTINO, format="ICO", sizes=[(lado, lado) for lado in TAMANOS],
                          append_images=imagenes[:-1])
        imagenes[-1].save(DESTINO.with_suffix(".png"))           # para la ventana y los documentos
    print("Ícono:", DESTINO.relative_to(RAIZ))


if __name__ == "__main__":
    main()
