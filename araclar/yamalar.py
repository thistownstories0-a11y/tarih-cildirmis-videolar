"""animation-engine yamaları: Türkçe yazı tipi ve hızlı 1080p render."""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent

root = Path(sys.argv[1])
fonts = root / "engine" / "fonts"
if not (fonts / "Fredoka-TR.ttf").exists():
    s = instancer.instantiateVariableFont(TTFont(fonts / "Fredoka.ttf"), {"wght": 700, "wdth": 100})
    glyf, hmtx, order = s["glyf"], s["hmtx"], s.getGlyphOrder()

    def b(n):
        g = glyf[n]; g.recalcBounds(glyf); return g.xMin, g.xMax, g.yMin, g.yMax

    def comp(new, base, mark, uni, dy):
        dx = round((b(base)[0] + b(base)[1]) / 2 - (b(mark)[0] + b(mark)[1]) / 2)
        g = Glyph(); g.numberOfContours = -1; g.components = []
        for n, x, y, fl in ((base, 0, 0, 0x204), (mark, dx, dy, 0x4)):
            c = GlyphComponent(); c.glyphName, c.x, c.y, c.flags = n, x, y, fl; g.components.append(c)
        glyf.glyphs[new] = g; order.append(new); hmtx.metrics[new] = hmtx.metrics[base]
        for t in s["cmap"].tables:
            if t.isUnicode(): t.cmap[uni] = new

    comp("scedilla.tr", "s", "cedilla", 0x15F, 0)
    comp("Scedilla.tr", "S", "cedilla", 0x15E, 0)
    comp("gbreve.tr", "g", "breve", 0x11F, 0)
    comp("Gbreve.tr", "G", "breve", 0x11E, b("G")[3] + 40 - b("breve")[2])
    comp("Idot.tr", "I", "dotaccent", 0x130, b("I")[3] + 50 - b("dotaccent")[2])
    s.setGlyphOrder(order); s["maxp"].numGlyphs = len(order); s["post"].formatType = 3.0
    s.save(fonts / "Fredoka-TR.ttf")

p = root / "engine" / "export" / "__init__.py"
t = p.read_text()
old = '''    font = ImageFont.truetype(str(Path(__file__).parents[1] / "fonts" / "Fredoka.ttf"), size)
    font.set_variation_by_name("Bold")
    return font'''
if "Fredoka-TR" not in t and old in t:
    p.write_text(t.replace(old, '''    tr = Path(__file__).parents[1] / "fonts" / "Fredoka-TR.ttf"
    if tr.exists():
        return ImageFont.truetype(str(tr), size)
''' + old))

p = root / "engine" / "renderer" / "__init__.py"
t = p.read_text()
if "ENGINE_FAST" not in t:
    t = t.replace('"""\n', '"""\nimport os\n', 1)
    t = t.replace('''        size = {540: (810, 1440), 1080: (1350, 2400), 2160: (2700, 4800)}[width]''',
                  '''        size = {540: (810, 1440), 1080: (1350, 2400), 2160: (2700, 4800)}[width]
        self.fast = bool(os.environ.get("ENGINE_FAST")) and width == 1080
        if self.fast:
            size = (1080, 1920)''', 1)
    t = t.replace("if self.w == 540 else (20", "if self.w == 540 or self.fast else (20", 1)
    p.write_text(t)
p = root / "engine" / "lighting" / "__init__.py"
t = p.read_text()
if '"firtina"' not in t:
    t = t.replace('''    "alpine": ((-0.824, 0.557, -0.105), 0.0, 0.0),
}''', '''    "alpine": ((-0.824, 0.557, -0.105), 0.0, 0.0),
    "firtina": ((-0.35, 0.88, 0.3), 0.0, 0.62),
    "col": ((-0.62, 0.74, 0.25), 0.42, 0.0),
    "aksam": ((0.9, 0.12, -0.42), 1.0, 0.1),
}''')
    p.write_text(t)
print("yamalar uygulandı")
