"""Embed Unicode mappings for the Adobe-GB1 CID fonts used by XeLaTeX."""

import argparse
import io
from pathlib import Path
import re
import shutil

from fontTools.cffLib import CFFFontSet
import pymupdf
from pymupdf import mupdf


def unicode_cmap(cids, font_ref):
    """Identity-H encodes the CID, not the glyph's index in the CFF subset."""
    lookup = mupdf.pdf_load_system_cmap("Adobe-GB1-UCS2")
    lines = [
        "/CIDInit /ProcSet findresource begin", "12 dict begin", "begincmap",
        "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
        f"/CMapName /MyCVPR-GB1-{font_ref}-UCS def", "/CMapType 2 def",
        "1 begincodespacerange", "<0000> <FFFF>", "endcodespacerange",
    ]
    # A bfchar section can contain at most 100 entries.
    for start in range(0, len(cids), 100):
        chunk = cids[start:start + 100]
        lines.append(f"{len(chunk)} beginbfchar")
        for cid in chunk:
            cp = mupdf.pdf_lookup_cmap(lookup, cid)
            if not 0 < cid <= 0xFFFF or not 0 < cp <= 0x10FFFF or cp == 0xFFFD:
                raise ValueError(f"Missing Adobe-GB1 mapping for CID {cid}")
            lines.append(f"<{cid:04X}> <{chr(cp).encode('utf-16-be').hex().upper()}>")
        lines.append("endbfchar")
    lines.extend(["endcmap", "CMapName currentdict /CMap defineresource pop", "end", "end", ""])
    return "\n".join(lines).encode("ascii")


def embed(doc):
    fonts = {font[0]: font for page in doc for font in page.get_fonts()}
    changed = 0
    for ref, _, kind, name, _, encoding in fonts.values():
        if kind != "Type0" or doc.xref_get_key(ref, "ToUnicode")[0] != "null":
            continue
        # Restrict the patch to embedded, CID-keyed Chinese CFF subsets.
        child = re.fullmatch(r"\[\s*(\d+) \d+ R\s*\]", doc.xref_get_key(ref, "DescendantFonts")[1])
        if not child:
            raise ValueError(f"Unexpected descendant font in {name}")
        descendant = int(child[1])
        collection = tuple(doc.xref_get_key(descendant, "CIDSystemInfo/" + key)[1]
                           for key in ("Registry", "Ordering"))
        if collection != ("Adobe", "GB1"):
            if "Fandol" in name:
                raise ValueError(f"Unexpected character collection in {name}: {collection}")
            continue
        if encoding != "Identity-H" or doc.xref_get_key(descendant, "Subtype")[1] != "/CIDFontType0":
            raise ValueError(f"Unsupported Adobe-GB1 encoding or font type in {name}")
        data = doc.extract_font(ref)[3]
        if not data:
            raise ValueError(f"Font {name} is not embedded")
        cff = CFFFontSet()
        cff.decompile(io.BytesIO(data), None)
        subset = cff[0]
        if subset.ROS[:2] != collection or subset.charset[0] != ".notdef":
            raise ValueError(f"Unexpected CFF charset in {name}")
        cids = sorted(int(glyph.removeprefix("cid")) for glyph in subset.charset[1:])
        if not cids or len(cids) != len(set(cids)):
            raise ValueError(f"Invalid CID list in {name}")
        cmap = unicode_cmap(cids, ref)
        stream = doc.get_new_xref()
        doc.update_object(stream, "<<>>")
        doc.update_stream(stream, cmap)
        doc.xref_set_key(ref, "ToUnicode", f"{stream} 0 R")
        changed += 1
        print(f"{name}: embedded {len(cids)} Unicode mappings")
    return changed


def prepare(source, destination, log=None):
    if source.resolve() == destination.resolve():
        raise ValueError("Keep the original PDF for the offline rendering comparison")
    if log:
        missing = [line for line in log.read_text(encoding="utf-8", errors="replace").splitlines()
                   if line.startswith("Missing character:")]
        if missing:
            raise ValueError(f"XeLaTeX reported {len(missing)} missing glyph(s). {missing[0]}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(source) as original:
        if not original.is_pdf or original.needs_pass or original.is_repaired or not len(original):
            raise ValueError("Expected a readable, unencrypted PDF")
        count = embed(original)
        if count:
            original.save(destination, garbage=3, deflate=True)
        else:
            shutil.copyfile(source, destination)
    with pymupdf.open(source) as before, pymupdf.open(destination) as after:
        if len(before) != len(after) or before.get_toc() != after.get_toc():
            raise ValueError("Pages or bookmarks changed")
        for page, out in zip(before, after):
            if (page.rect != out.rect or page.read_contents() != out.read_contents()
                    or page.get_text() != out.get_text() or len(page.get_links()) != len(out.get_links())):
                raise ValueError(f"Unexpected page content change on page {page.number + 1}")
        print(f"Verified {len(after)} pages, {count} font mappings added")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--log", type=Path, help="check the XeLaTeX log for missing glyphs")
    args = parser.parse_args()
    prepare(args.source, args.destination, args.log)
