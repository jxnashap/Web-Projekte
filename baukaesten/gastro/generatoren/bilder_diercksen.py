"""Bilder für Restaurant Café Diercksen: Quellen aus .preview-cache (Asset-Bridge) → WebP in zwei Breiten."""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / ".preview-cache/diercksen"
M = SRC / "mirror/restaurant-cafe-diercksen.de/images"
OUT = ROOT / "webseiten/cafe-diercksen/img"

BILDER = {
    "haus": M / "restaurant-cafe-diercksen_1.jpg",
    "gastraum-weit": M / "header/restaurant-cafe-diercksen_kinderkarte.jpg",
    "tisch-aperitivo": M / "header/restaurant-cafe-diercksen_speisekarte-mittagstisch.jpg",
    "tisch": M / "header/restaurant-cafe-diercksen_speisekarte.jpg",
    "erbsensuppe": M / "restaurant-cafe-diercksen_mittagstisch.jpg",
    "tisch-hoch": M / "restaurant-cafe-diercksen_resevieren-2.jpg",
    "aquarell": M / "restaurant-cafe-diercksen_zeichnung.jpg",
    "terrasse-oben": SRC / "ig/01.jpg",
    "gastraum": SRC / "ig/03.jpg",
    "terrasse": SRC / "ig/05.jpg",
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, src in BILDER.items():
        im = Image.open(src).convert("RGB")
        for width in (1200, 640):
            copy = im.copy()
            if copy.width > width:
                copy = copy.resize((width, round(copy.height * width / copy.width)), Image.LANCZOS)
            suffix = "" if width == 1200 else "-s"
            copy.save(OUT / f"{name}{suffix}.webp", "WEBP", quality=76, method=6)
        print(name, im.size)


if __name__ == "__main__":
    main()
