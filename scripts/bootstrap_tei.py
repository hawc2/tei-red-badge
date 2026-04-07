#!/usr/bin/env python3
"""
Bootstrap script: downloads The Red Badge of Courage from Project Gutenberg
and generates a TEI P5 XML skeleton with structural encoding for all 24 chapters.

PROVENANCE SCRIPT — RUN ONCE TO CREATE red-badge.xml FROM SCRATCH.
Kept in the repository as part of the edition's provenance trail.
Running this again will overwrite red-badge.xml and erase every subsequent
semantic enrichment (entity tags, apparatus, editorial notes, dialect
choices). If the file already exists, do not run this script.
"""

import re
import urllib.request
import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path

GUTENBERG_URL = "https://www.gutenberg.org/ebooks/73.txt.utf-8"
OUTPUT = Path(__file__).resolve().parent.parent / "red-badge.xml"


def download_text():
    print("Downloading from Project Gutenberg...")
    with urllib.request.urlopen(GUTENBERG_URL) as resp:
        return resp.read().decode("utf-8")


def strip_gutenberg(raw):
    """Remove Project Gutenberg header and footer."""
    # Normalize line endings
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    start = re.search(r"\*\*\*\s*START OF TH(?:IS|E) PROJECT GUTENBERG", raw)
    end = re.search(r"\*\*\*\s*END OF TH(?:IS|E) PROJECT GUTENBERG", raw)
    if start and end:
        text = raw[start.end():end.start()]
    else:
        text = raw
    # Strip any remaining Gutenberg preamble before Chapter I
    ch1 = re.search(r"(?m)^Chapter\s+I\.", text)
    if ch1:
        text = text[ch1.start():]
    return text.strip()


def split_chapters(text):
    """Split text into chapters by 'Chapter N' headings."""
    # Match chapter headings like "Chapter I.", "Chapter II.", etc.
    parts = re.split(r"(?m)^(Chapter\s+[IVXLC]+\.?)\s*\n", text)
    chapters = []
    i = 1  # parts[0] is empty or pre-chapter text
    while i < len(parts) - 1:
        heading = parts[i].strip().rstrip(".")
        body = parts[i + 1].strip()
        chapters.append((heading, body))
        i += 2
    return chapters


def text_to_paragraphs(body):
    """Split chapter body into paragraphs (double newline separated)."""
    raw_paras = re.split(r"\n\s*\n", body)
    paras = []
    for p in raw_paras:
        cleaned = re.sub(r"\s+", " ", p.strip())
        if cleaned:
            paras.append(cleaned)
    return paras


def escape_xml(text):
    """Escape XML special characters."""
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;"))


def roman_to_int(roman):
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total = 0
    prev = 0
    for ch in reversed(roman.upper()):
        v = vals.get(ch, 0)
        if v < prev:
            total -= v
        else:
            total += v
        prev = v
    return total


def build_tei_xml(chapters):
    """Build the full TEI XML document as a string."""
    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append('<?xml-model href="http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng"')
    lines.append('  type="application/xml" schematypens="http://relaxng.org/ns/structure/1.0"?>')
    lines.append('<TEI xmlns="http://www.tei-c.org/ns/1.0">')
    lines.append("")

    # ── teiHeader ──
    lines.append("  <teiHeader>")

    # fileDesc
    lines.append("    <fileDesc>")
    lines.append("      <titleStmt>")
    lines.append("        <title>The Red Badge of Courage: An Episode of the American Civil War</title>")
    lines.append("        <title type=\"sub\">A TEI P5 Critical Edition</title>")
    lines.append('        <author xml:id="crane">Stephen Crane (1871-1900)</author>')
    lines.append("        <respStmt>")
    lines.append("          <resp>TEI encoding</resp>")
    lines.append('          <name xml:id="encoder">Workshop Encoder</name>')
    lines.append("        </respStmt>")
    lines.append("      </titleStmt>")
    lines.append("      <publicationStmt>")
    lines.append("        <publisher>Digital Humanities Workshop</publisher>")
    lines.append('        <date when="2026">2026</date>')
    lines.append("        <availability>")
    lines.append('          <licence target="https://creativecommons.org/publicdomain/zero/1.0/">')
    lines.append("            Public Domain. Source text from Project Gutenberg.")
    lines.append("          </licence>")
    lines.append("        </availability>")
    lines.append("      </publicationStmt>")
    lines.append("      <sourceDesc>")
    lines.append("        <listWit>")
    lines.append('          <witness xml:id="A1895">')
    lines.append("            <bibl>")
    lines.append("              <title>The Red Badge of Courage: An Episode of the American Civil War</title>")
    lines.append("              <author>Stephen Crane</author>")
    lines.append('              <publisher>D. Appleton &amp; Company</publisher>')
    lines.append('              <pubPlace>New York</pubPlace>')
    lines.append('              <date when="1895-10">October 1895</date>')
    lines.append("              <note>First book edition. Approximately 5,000 words excised from Crane's manuscript by editor Ripley Hitchcock.</note>")
    lines.append("            </bibl>")
    lines.append("          </witness>")
    lines.append('          <witness xml:id="MS">')
    lines.append("            <bibl>")
    lines.append("              <title>Manuscript of The Red Badge of Courage</title>")
    lines.append("              <author>Stephen Crane</author>")
    lines.append('              <date notBefore="1893" notAfter="1894">1893-1894</date>')
    lines.append("              <note>Crane's holograph manuscript, now held at the University of Virginia Library. Contains approximately 5,000 additional words cut from the 1895 edition.</note>")
    lines.append("            </bibl>")
    lines.append("          </witness>")
    lines.append('          <witness xml:id="VA1982">')
    lines.append("            <bibl>")
    lines.append("              <title>The Red Badge of Courage: An Episode of the American Civil War</title>")
    lines.append("              <author>Stephen Crane</author>")
    lines.append("              <editor>Fredson Bowers</editor>")
    lines.append('              <publisher>University Press of Virginia</publisher>')
    lines.append('              <date when="1975">1975</date>')
    lines.append("              <note>Volume II of The Works of Stephen Crane. Scholarly edition restoring manuscript readings.</note>")
    lines.append("            </bibl>")
    lines.append("          </witness>")
    lines.append("        </listWit>")
    lines.append("      </sourceDesc>")
    lines.append("    </fileDesc>")

    # encodingDesc
    lines.append("    <encodingDesc>")
    lines.append("      <projectDesc>")
    lines.append("        <p>This electronic critical edition encodes the 1895 Appleton first edition as the base text,")
    lines.append("        with apparatus entries recording substantive variants from Crane's manuscript. Named entities")
    lines.append("        (persons and places) are tagged throughout. Chapters 1-3 receive full rich encoding including")
    lines.append("        dialogue attribution, critical apparatus, and editorial notes.</p>")
    lines.append("      </projectDesc>")
    lines.append("      <editorialDecl>")
    lines.append("        <p>Original spelling and punctuation of the 1895 edition preserved. Crane's dialect spellings")
    lines.append('        (e.g., "yeh" for "you", "th\'" for "the") retained in the base text with regularized forms')
    lines.append("        available via choice/orig/reg markup in richly encoded chapters.</p>")
    lines.append("      </editorialDecl>")
    lines.append("      <refsDecl>")
    lines.append('        <citeStructure match="//div[@type=\'chapter\']" use="@n">')
    lines.append('          <citeData property="dc:title" use="head"/>')
    lines.append("        </citeStructure>")
    lines.append("      </refsDecl>")
    lines.append("    </encodingDesc>")

    # profileDesc
    lines.append("    <profileDesc>")
    lines.append("      <langUsage>")
    lines.append('        <language ident="en">English</language>')
    lines.append("      </langUsage>")
    lines.append("      <particDesc>")
    lines.append("        <listPerson>")

    persons = [
        ("henry", "Henry Fleming", "The protagonist; a young Union private. Most often referred to as &quot;the youth.&quot;"),
        ("jim", "Jim Conklin", "Henry's childhood friend; a tall Union soldier. Referred to as &quot;the tall soldier.&quot;"),
        ("wilson", "Wilson", "A loud, initially boastful soldier who matures through combat. Referred to as &quot;the loud soldier.&quot;"),
        ("tattered", "The Tattered Soldier", "A wounded soldier Henry encounters after fleeing. Never named."),
        ("lieutenant", "The Lieutenant", "Henry's company officer, young and courageous. Named Hasbrouck in the manuscript."),
        ("mother", "Henry's Mother", "Appears only in Henry's recollections of leaving home."),
    ]
    for pid, name, note in persons:
        lines.append(f'          <person xml:id="{pid}">')
        lines.append(f"            <persName>{escape_xml(name)}</persName>")
        lines.append(f"            <note>{note}</note>")
        lines.append(f"          </person>")

    lines.append("        </listPerson>")
    lines.append("      </particDesc>")
    lines.append("      <settingDesc>")
    lines.append("        <listPlace>")

    places = [
        ("camp", "The Camp", "The Union Army encampment where the novel opens, along a river."),
        ("river", "The River", "An unspecified river near the camp; likely modeled on the Rappahannock."),
        ("battlefield", "The Battlefield", "The fields and woods where the regiment engages Confederate forces. Based on the Battle of Chancellorsville (May 1863)."),
        ("washington", "Washington", "Referenced as a distant seat of power and rumor."),
    ]
    for plid, name, note in places:
        lines.append(f'          <place xml:id="{plid}">')
        lines.append(f"            <placeName>{escape_xml(name)}</placeName>")
        lines.append(f"            <note>{escape_xml(note)}</note>")
        lines.append(f"          </place>")

    lines.append("        </listPlace>")
    lines.append("      </settingDesc>")
    lines.append("      <textClass>")
    lines.append('        <keywords scheme="lcsh">')
    lines.append("          <term>United States--History--Civil War, 1861-1865--Fiction</term>")
    lines.append("          <term>Psychological fiction</term>")
    lines.append("          <term>War stories</term>")
    lines.append("          <term>Soldiers--Fiction</term>")
    lines.append("        </keywords>")
    lines.append("      </textClass>")
    lines.append("    </profileDesc>")

    # revisionDesc
    lines.append("    <revisionDesc>")
    lines.append('      <change when="2026-03-19" who="#encoder">Initial TEI encoding generated from Project Gutenberg plain text.</change>')
    lines.append("    </revisionDesc>")
    lines.append("  </teiHeader>")
    lines.append("")

    # ── text/body ──
    lines.append("  <text>")
    lines.append("    <front>")
    lines.append("      <titlePage>")
    lines.append("        <docTitle>")
    lines.append("          <titlePart type=\"main\">The Red Badge of Courage</titlePart>")
    lines.append("          <titlePart type=\"sub\">An Episode of the American Civil War</titlePart>")
    lines.append("        </docTitle>")
    lines.append("        <docAuthor>Stephen Crane</docAuthor>")
    lines.append('        <docImprint><pubPlace>New York</pubPlace><publisher>D. Appleton &amp; Company</publisher><date when="1895">1895</date></docImprint>')
    lines.append("      </titlePage>")
    lines.append("    </front>")
    lines.append("    <body>")

    for heading, body in chapters:
        # Extract roman numeral
        m = re.search(r"Chapter\s+([IVXLC]+)", heading, re.IGNORECASE)
        if m:
            n = roman_to_int(m.group(1))
        else:
            n = "?"
        lines.append(f'      <div type="chapter" n="{n}">')
        lines.append(f"        <head>{escape_xml(heading)}</head>")

        paras = text_to_paragraphs(body)
        for j, para in enumerate(paras, 1):
            lines.append(f"        <p>{escape_xml(para)}</p>")

        lines.append("      </div>")
        lines.append("")

    lines.append("    </body>")
    lines.append("  </text>")
    lines.append("</TEI>")

    return "\n".join(lines)


def main():
    raw = download_text()
    text = strip_gutenberg(raw)
    chapters = split_chapters(text)
    print(f"Found {len(chapters)} chapters.")

    xml = build_tei_xml(chapters)
    OUTPUT.write_text(xml, encoding="utf-8")
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
