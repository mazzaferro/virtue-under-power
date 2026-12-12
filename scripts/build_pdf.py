"""Builds submission/virtue-under-power.pdf from submission/paper.html with headless Chrome.

Two steps keep the PDF sharp in every viewer:
1. The paper's typefaces (Linux Libertine O and Linux Biolinum O, from the fonts-linuxlibertine package) are
   OpenType files with PostScript outlines, which Chrome embeds as Type 3 fonts; many PDF viewers draw Type 3
   without smoothing, so the text looks blurred. This script converts them to TrueType outlines (fontTools'
   otf2ttf recipe) and declares them with @font-face, so Chrome embeds ordinary outline fonts.
2. The SVG figures are written into the page instead of being linked with <img>, so that their text uses the
   same fonts. They stay vector graphics: nothing is rasterised.

The page served for reading (paper.html) is left as it is; the build writes submission/.build/.
Needs fontTools (see requirements-figures.txt) and google-chrome.
Usage: python3 scripts/build_pdf.py
"""
import re
import subprocess
import sys
from pathlib import Path

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / 'submission'
BUILD = SUB / '.build'
SYSTEM = Path('/usr/share/fonts/opentype/linux-libertine')
FONTS = [  # (file, family, weight, style)
    ('LinLibertine_R', 'Linux Libertine O', 'normal', 'normal'),
    ('LinLibertine_RB', 'Linux Libertine O', 'bold', 'normal'),
    ('LinLibertine_RI', 'Linux Libertine O', 'normal', 'italic'),
    ('LinLibertine_RBI', 'Linux Libertine O', 'bold', 'italic'),
    ('LinBiolinum_R', 'Linux Biolinum O', 'normal', 'normal'),
    ('LinBiolinum_RB', 'Linux Biolinum O', 'bold', 'normal'),
    ('LinBiolinum_RI', 'Linux Biolinum O', 'normal', 'italic'),
]


def otf_to_ttf(src, dst):
    """fontTools' otf2ttf recipe: cubic PostScript outlines to quadratic TrueType outlines."""
    font = TTFont(src)
    order = font.getGlyphOrder()
    glyphset = font.getGlyphSet()
    glyphs = {}
    for name in glyphset.keys():
        pen = TTGlyphPen(glyphset)
        glyphset[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        glyphs[name] = pen.glyph()
    font['loca'] = newTable('loca')
    font['glyf'] = glyf = newTable('glyf')
    glyf.glyphOrder = order
    glyf.glyphs = glyphs
    del font['CFF ']
    if 'VORG' in font:
        del font['VORG']
    glyf.compile(font)
    hmtx = font['hmtx']
    for name, g in glyf.glyphs.items():
        if hasattr(g, 'xMin'):
            hmtx[name] = (hmtx[name][0], g.xMin)
    font['maxp'] = maxp = newTable('maxp')
    maxp.tableVersion = 0x00010000
    for attr in ('maxZones',):
        setattr(maxp, attr, 1)
    for attr in ('maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs',
                 'maxStackElements', 'maxSizeOfInstructions'):
        setattr(maxp, attr, 0)
    maxp.maxComponentElements = max((len(getattr(g, 'components', []) or []) for g in glyphs.values()), default=0)
    maxp.compile(font)
    post = font['post']
    post.formatType, post.extraNames, post.mapping, post.glyphOrder = 2.0, [], {}, order
    try:
        post.compile(font)
    except OverflowError:
        post.formatType = 3.0
    font.sfntVersion = '\x00\x01\x00\x00'
    font.save(dst)


def inline_svg(match):
    src = (SUB / match.group('src')).resolve()
    svg = src.read_text(encoding='utf-8')
    svg = re.sub(r'<\?xml[^>]*\?>\s*', '', svg)
    svg = re.sub(r'<!DOCTYPE[^>]*>\s*', '', svg)
    alt = match.group('alt').replace('"', '&quot;')
    # the figure fills the column width, as the <img> did
    svg = re.sub(r'<svg\b', f'<svg role="img" aria-label="{alt}" style="width:100%;height:auto;display:block"', svg, count=1)
    svg = re.sub(r'(<svg[^>]*?)\s(width|height)="[^"]*"', r'\1', svg, count=2)
    return svg


def main():
    (BUILD / 'fonts').mkdir(parents=True, exist_ok=True)
    faces = []
    for name, family, weight, style in FONTS:
        ttf = BUILD / 'fonts' / f'{name}.ttf'
        if not ttf.exists():
            otf_to_ttf(SYSTEM / f'{name}.otf', ttf)
        faces.append(f'@font-face {{ font-family: "{family}"; src: url("fonts/{name}.ttf") format("truetype"); '
                     f'font-weight: {weight}; font-style: {style}; }}')
    html = (SUB / 'paper.html').read_text(encoding='utf-8')
    html = html.replace('<style>', '<style>\n  ' + '\n  '.join(faces) + '\n', 1)
    html, n = re.subn(r'<img src="(?P<src>[^"]+\.svg)" alt="(?P<alt>[^"]*)">', inline_svg, html)
    (BUILD / 'paper-print.html').write_text(html, encoding='utf-8')
    out = SUB / 'virtue-under-power.pdf'
    subprocess.run(['google-chrome', '--headless', '--no-pdf-header-footer', f'--print-to-pdf={out}',
                    str(BUILD / 'paper-print.html')], check=True, capture_output=True)
    fonts = subprocess.run(['pdffonts', str(out)], capture_output=True, text=True).stdout
    pages = re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', str(out)], capture_output=True, text=True).stdout)
    print(f'{out}: {pages.group(1)} pages, {n} figures inlined')
    type3 = [line for line in fonts.splitlines() if 'Type 3' in line]
    print('Type 3 fonts:', len(type3))
    for line in type3:
        print('  ', line)
    return 0 if not type3 else 1


if __name__ == '__main__':
    sys.exit(main())
