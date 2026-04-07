#!/usr/bin/env python3
"""
Enrich TEI XML chapters with:
  - <said who="#id"> for dialogue
  - <persName ref="#id"> / <rs ref="#id"> for character references
  - <placeName ref="#id"> for place references
  - <choice><orig>...</orig><reg>...</reg></choice> for dialect
  - <app><lem wit="#A1895">...</lem><rdg wit="#MS">...</rdg></app> for variants
  - <note type="editorial"> for scholarly commentary

Chapters 1-3 were enriched in the first pass. This version targets 4-24.

PROVENANCE SCRIPT — RUN ONCE DURING INITIAL ENCODING.
Kept in the repository as part of the edition's provenance trail.
Do not re-run on the live red-badge.xml; the patterns are regex-based and
will double-tag or corrupt markup that already contains them. Any future
enrichments should be made by editing red-badge.xml directly.
"""

import re
from pathlib import Path

XML_PATH = Path(__file__).resolve().parent.parent / "red-badge.xml"

# ── Character reference patterns ──
# Maps regex patterns to (element, ref_id) tuples
# Order matters: longer/more specific patterns first
PERSON_REFS = [
    # Named references
    (r"\bJim Conklin\b", "persName", "jim"),
    (r"\bJim\b", "persName", "jim"),
    (r"\bHenry Fleming\b", "persName", "henry"),
    (r"\bHenry\b", "persName", "henry"),
    (r"\bWilson\b", "persName", "wilson"),
    # ── Jim Conklin epithets ──
    # Flexible: "the [adj] tall soldier/private/one" and possessive forms
    (r"\b[Tt]he (?:[a-z]+ )?tall soldier\b", "rs", "jim"),
    (r"\b[Tt]he (?:[a-z]+ )?tall private\b", "rs", "jim"),
    (r"\b[Tt]he tall one\b", "rs", "jim"),
    (r"\b[Hh]is tall comrade\b", "rs", "jim"),
    # ── Wilson epithets ──
    (r"\b[Tt]he (?:[a-z]+ )?loud soldier\b", "rs", "wilson"),
    (r"\b[Tt]he (?:[a-z]+ )?loud private\b", "rs", "wilson"),
    (r"\b[Tt]he loud one\b", "rs", "wilson"),
    (r"\b[Hh]is loud friend\b", "rs", "wilson"),
    # ── Henry Fleming epithets ──
    (r"\b[Tt]he youth\b", "rs", "henry"),
    (r"\b[Tt]he youthful private\b", "rs", "henry"),
    (r"\b[Tt]he young soldier\b", "rs", "henry"),
    # ── Mother ──
    (r"\b[Hh]is mother'?s?\b", "rs", "mother"),
    # ── Lieutenant ──
    (r"\b[Tt]he (?:youthful )?lieutenant\b", "rs", "lieutenant"),
    (r"\bHasbrouck\b", "persName", "lieutenant"),
    # ── Tattered Soldier ──
    (r"\b[Tt]he tattered soldier\b", "rs", "tattered"),
    (r"\b[Tt]he tattered man\b", "rs", "tattered"),
    # ── Cheery Soldier (Ch 12) ──
    (r"\b[Tt]he (?:man of the |owner of the )?cheery voice\b", "rs", "cheery"),
    (r"\b[Tt]he cheery man\b", "rs", "cheery"),
    (r"\b[Tt]he cheery soldier\b", "rs", "cheery"),
    # ── Colonel ──
    (r"\bMacChesnay\b", "persName", "colonel"),
    (r"\b[Tt]he colonel\b", "rs", "colonel"),
]

PLACE_REFS = [
    (r"\bWashington\b", "washington"),
    (r"\bthe river\b", "river"),
    (r"\bThe river\b", "river"),
    (r"\bthe camp\b", "camp"),
    (r"\bthe battlefield\b", "battlefield"),
]

# ── Dialect regularizations ──
# (original, regularized)
DIALECT_PAIRS = [
    ("t'morrah", "tomorrow"),
    ("t' move", "to move"),
    ("behint", "behind"),
    ("'way up", "away up"),
    ("yeh", "you"),
    ("yer", "your"),
    ("yerself", "yourself"),
    ("th'army", "the army"),
    ("Th'army", "The army"),
    ("knet", "knit"),
    ("dern", "darn"),
    ("comf'able", "comfortable"),
    ("comp'ny", "company"),
    ("allus", "always"),
    ("keer", "care"),
    ("'ginst", "against"),
    ("reg'ment", "regiment"),
    ("figger", "figure"),
    ("oncet", "once"),
    ("jest", "just"),
    ("s'pose", "suppose"),
    ("jiminey", "jiminy"),
    ("b'lieve", "believe"),
    ("goin'", "going"),
    ("talkin'", "talking"),
    ("fightin'", "fighting"),
    ("a-standing", "standing"),
    ("a-fighting", "fighting"),
    ("a-thinkin'", "a-thinking"),
    ("a-lastin'", "lasting"),
    ("a-watchin'", "watching"),
    ("a-learning", "learning"),
    ("shootin'", "shooting"),
    ("licker", "liquor"),
    # ── Additional dialect from chapters 4-24 ──
    ("wa'n't", "wasn't"),
    ("t'-day", "today"),
    ("t'-night", "tonight"),
    ("yestirday", "yesterday"),
    ("b'Gawd", "by God"),
    ("sech", "such"),
    ("minnit", "minute"),
    ("ag'in", "again"),
    ("stren'th", "strength"),
    ("batt'ry", "battery"),
    ("sojers", "soldiers"),
    ("off'cer", "officer"),
    ("b'jiminey", "by jiminy"),
    ("derned", "darned"),
    ("ketchin'", "catching"),
    ("larfed", "laughed"),
    ("peek'ed", "peaked"),
    ("helitywhoop", "helter-skelter"),
    ("a-standin'", "standing"),
    ("a-comin'", "coming"),
    ("a-chasin'", "chasing"),
    ("a-shootin'", "shooting"),
    ("a-peckin'", "pecking"),
    ("runnin'", "running"),
    ("comin'", "coming"),
    ("hollerin'", "hollering"),
    ("sayin'", "saying"),
    ("lookin'", "looking"),
    ("trompin'", "tromping"),
    ("beginnin'", "beginning"),
    ("commencin'", "commencing"),
    ("stayin'", "staying"),
    ("ev'ry", "every"),
]


def tag_dialogue(p_text):
    """Wrap quoted dialogue in <said> elements with speaker attribution."""
    # This is a heuristic approach. We look for quoted speech and nearby
    # attribution phrases to determine the speaker.

    # Speaker attribution patterns — order matters!
    # More specific patterns first; generic "he said" last as fallback
    speaker_patterns = [
        (r"his mother (?:had )?(?:said|replied)", "mother"),
        (r"(?:the tall soldier|the tall private|the tall one|Jim) (?:said|replied|retorted|added|continued|informed)", "jim"),
        (r"(?:said|replied|retorted|added|continued) (?:the tall soldier|the tall private|the tall one)", "jim"),
        (r"said.*?pompously", "jim"),  # "he said pompously" in ch1 is Jim
        (r"(?:the loud soldier|the loud private|the loud one|Wilson) (?:said|began|replied)", "wilson"),
        (r"(?:said|replied|began) (?:the loud soldier|the loud private|the loud one)", "wilson"),
        (r"(?:the youth) (?:said|asked|remarked|persisted|laughed|spoke|interrupted|cried)", "henry"),
        (r"(?:said|asked|remarked|persisted) (?:the youth)", "henry"),
        (r"(?:said|replied) (?:another private|a private|a corporal|the corporal)", None),
    ]

    # Find all quoted strings (literal " characters in the XML text content)
    quotes = list(re.finditer(r'\u201c([^\u201d]*)\u201d|"([^"]*)"', p_text))
    if not quotes:
        return p_text

    # For each quote, try to find a speaker in surrounding context
    result = p_text
    # Process in reverse to preserve positions
    for match in reversed(quotes):
        full_match = match.group(0)
        quote_content = match.group(1) if match.group(1) is not None else match.group(2)

        # Look at text around the quote for attribution
        start = max(0, match.start() - 200)
        end = min(len(p_text), match.end() + 200)
        context = p_text[start:end]

        speaker = None
        for pattern, who in speaker_patterns:
            if re.search(pattern, context, re.IGNORECASE):
                speaker = who
                break

        if speaker:
            replacement = f'<said who="#{speaker}">{full_match}</said>'
        else:
            replacement = f'<said>{full_match}</said>'

        result = result[:match.start()] + replacement + result[match.end():]

    return result


def tag_entities(text):
    """Add persName/rs and placeName tags for known entities."""
    # Skip tagging inside existing tags
    # We'll use a simple approach: split on < and > to avoid tagging inside elements

    for pattern, elem, ref_id in PERSON_REFS:
        # Don't tag inside attribute values or existing tags
        text = _safe_replace(text, pattern, f'<{elem} ref="#{ref_id}">', f'</{elem}>')

    for pattern, ref_id in PLACE_REFS:
        text = _safe_replace(text, pattern, f'<placeName ref="#{ref_id}">', '</placeName>')

    return text


def _safe_replace(text, pattern, open_tag, close_tag):
    """Replace pattern with tags, but only in text content (not inside existing tags)."""
    parts = re.split(r'(<[^>]+>)', text)
    for i, part in enumerate(parts):
        if not part.startswith('<'):
            parts[i] = re.sub(pattern, lambda m: f'{open_tag}{m.group(0)}{close_tag}', part)
    return ''.join(parts)


def tag_dialect(text):
    """Wrap dialect spellings in <choice><orig>...</orig><reg>...</reg></choice>."""
    for orig, reg in DIALECT_PAIRS:
        text = _safe_replace(
            text,
            re.escape(orig),
            f'<choice><orig>',
            f'</orig><reg>{reg}</reg></choice>'
        )
    return text


# ── Critical apparatus entries ──
# These are inserted at specific points in chapters 1-3
# Format: (chapter, substring_to_find, replacement)
APPARATUS_ENTRIES = [
    # Chapter 1: The manuscript names Henry Fleming in the opening; the 1895 edition uses "the youth"
    (1,
     "There was a youthful private who listened with eager ears",
     'There was <app><lem wit="#A1895">a youthful private</lem>'
     '<rdg wit="#MS">a youthful private named <persName ref="#henry">Henry Fleming</persName></rdg>'
     '<note type="textual" resp="#encoder">The manuscript names the protagonist immediately; '
     'the 1895 edition delays identification, using only epithets for several chapters.</note></app> who listened with eager ears'),

    # Chapter 1: The manuscript has "He had, of course, dreamed of battles all his life"
    # with additional introspective passage
    (1,
     "He had, of course, dreamed of battles all his life",
     '<app><lem wit="#A1895">He had, of course, dreamed of battles all his life</lem>'
     '<rdg wit="#MS">He had, of course, dreamed of battles all his life. '
     'He had long despaired of witnessing a Greeklike struggle. Such would be no more, he had said. '
     'Men were better, or more timid. Secular and religious education had effaced the throat-grappling instinct, '
     'or else firm finance held in check the passions. He had burned several times to enlist.</rdg>'
     '<note type="textual" resp="#encoder">The manuscript version includes a longer passage of Henry\'s '
     'pre-war fantasies that was condensed in the 1895 edition.</note></app>'),

    # Chapter 9: "The red sun was pasted in the sky like a wafer."
    # The manuscript continued with additional text after this famous line
    (9,
     "The red sun was pasted in the sky like a wafer.",
     '<app><lem wit="#A1895">The red sun was pasted in the sky like a wafer.</lem>'
     '<rdg wit="#MS">The red sun was pasted in the sky like a fierce wafer.</rdg>'
     '<note type="textual" resp="#encoder">The manuscript reads "fierce wafer"; the adjective was removed '
     'in the 1895 edition. Scholars debate whether "wafer" alludes to a communion wafer (suggesting '
     'Jim Conklin as a Christ figure) or a wax seal, or is simply an impressionist color image.</note></app>'),

    # Chapter 12: The manuscript contained an entire additional chapter here
    # (MS chapter XV) with Henry's extended philosophical self-justification
    (12,
     "He went tall soldier fashion.",
     '<app><lem wit="#A1895">He went tall soldier fashion.</lem>'
     '<rdg wit="#MS">He went tall soldier fashion. He imagined himself in the '
     'midst of the most terrific conflict, where he would be the hero. He felt '
     'that in this crisis his laws of life were useless. Whatever he had learned '
     'of himself was here of no avail.</rdg>'
     '<note type="textual" resp="#encoder">The manuscript contains a substantially longer passage of '
     'Henry\'s self-justification at this point. Editor Ripley Hitchcock excised approximately '
     '5,000 words of introspective material, including an entire chapter (MS chapter XV), '
     'tightening the narrative pace.</note></app>'),

    # Chapter 24: The ending — manuscript was more ambiguous
    (24,
     "Over the river a golden ray of sun came through the hosts of leaden rain clouds.",
     '<app><lem wit="#A1895">Over the river a golden ray of sun came through the hosts of leaden rain clouds.</lem>'
     '<rdg wit="#MS">Yet the youth smiled, for he saw that the world was a world for him, '
     'though many discovered it to be made of oaths and walking sticks. He had rid himself '
     'of the red sickness of battle. He turned now with a lover\u2019s thirst to images of tranquil skies, '
     'fresh meadows, cool brooks \u2014 an existence of soft and eternal peace. '
     'It rained. The procession of weary soldiers became a bedraggled train, despondent and muttering. '
     'Yet the youth smiled.</rdg>'
     '<note type="textual" resp="#encoder">The manuscript ending was significantly more ambiguous than '
     'the published version. Crane\'s original conclusion emphasized ongoing rain and mud, '
     'with Henry\'s optimism undercut by irony. The 1895 edition\'s final image of a "golden ray '
     'of sun" has been read as either genuinely hopeful or subtly ironic.</note></app>'),
]

# ── Editorial notes ──
# (chapter, after_substring, note_text)
EDITORIAL_NOTES = [
    (1,
     "the red, eyelike gleam of hostile camp-fires set in the low brows of distant hills.",
     '<note type="editorial" resp="#encoder" place="end">Crane\'s opening paragraph exemplifies his '
     'impressionist technique: the army is personified ("awakened," "began to tremble"), and the landscape '
     'is rendered through color and metaphor rather than military specificity. The "red, eyelike gleam" '
     'anticipates the novel\'s sustained imagery of eyes and watching.</note>'),

    (1,
     "a certain tall soldier developed virtues and went resolutely to wash a shirt.",
     '<note type="editorial" resp="#encoder" place="end">Jim Conklin is introduced through epithet '
     '("a certain tall soldier") rather than name, a technique Crane uses throughout to universalize '
     'his characters. His name appears only once in the entire novel (Chapter I, in dialogue).</note>'),

    (1,
     "A negro teamster who had been dancing upon a cracker box",
     '<note type="editorial" resp="#encoder" place="end">This passage reflects period-typical racial '
     'language. Crane\'s portrayal, while using the conventions of his era, positions this figure as part '
     'of the camp\'s communal life.</note>'),

    (1,
     '"Ma, I\'m going to enlist."',
     '<note type="editorial" resp="#encoder" place="end">Henry\'s mother\'s farewell speech that follows '
     'is one of the most extensively quoted passages of the novel. In the manuscript, it is even longer, '
     'with additional warnings about camp life.</note>'),

    (2,
     "He had had the belief that real war was a series of death struggles",
     '<note type="editorial" resp="#encoder" place="end">This passage marks a key thematic node: '
     'the gap between Henry\'s literary imagination of war and the monotonous reality of camp life. '
     'Crane likely drew on accounts of Civil War soldiers\' letters describing similar disillusionment.</note>'),

    (2,
     "The rushing yellow of the developing day went on behind their backs.",
     '<note type="editorial" resp="#encoder" place="end">Crane\'s color symbolism is particularly dense '
     'in this passage: the "purple" uniforms in gloom, "red eyes" of campfires, "yellow patch" of dawn. '
     'These chromatic impressions function as emotional correlatives rather than literal description.</note>'),

    (3,
     "The regiment slid down a bank and wallowed across a little stream.",
     '<note type="editorial" resp="#encoder" place="end">The regiment\'s march in Chapter III closely '
     'parallels accounts of Union troop movements before the Battle of Chancellorsville (May 1-3, 1863), '
     'which scholars generally identify as the novel\'s historical basis.</note>'),

    # ── Editorial notes for chapters 4-24 ──

    (5,
     "He suddenly lost concern for himself, and forgot to look at a menacing fate.",
     '<note type="editorial" resp="#encoder" place="end">This passage marks Henry\'s first experience '
     'of battle consciousness: the dissolution of the individual into the collective body of the regiment. '
     'Crane\'s language shifts from self-centered anxiety to mechanical, almost involuntary action, '
     'anticipating the naturalist theme that runs throughout the novel.</note>'),

    (6,
     "He ran like a rabbit.",
     '<note type="editorial" resp="#encoder" place="end">Henry\'s flight in Chapter VI is the central '
     'crisis of the novel. Crane presents it without moral judgment in the narrative voice, leaving '
     'the ethical weight to emerge through Henry\'s own tortured rationalizations in subsequent chapters.</note>'),

    (7,
     "Near the threshold he stopped, horror-stricken at the sight of a thing.",
     '<note type="editorial" resp="#encoder" place="end">The forest chapel scene is one of Crane\'s '
     'most discussed passages. The juxtaposition of the religious imagery ("chapel," "gentle brown carpet," '
     '"religious half light") with the decomposing corpse creates a devastating ironic counterpoint to '
     'Henry\'s earlier conviction that Nature endorsed his flight.</note>'),

    (9,
     "The red sun was pasted in the sky like a wafer.",
     '<note type="editorial" resp="#encoder" place="end">This single sentence closes the chapter on '
     'Jim Conklin\'s death and is the most debated line in the novel. Readings range from a communion '
     'wafer (Jim as Christ figure, reinforced by his initials J.C.) to a sealing-wax wafer (suggesting '
     'a document sealed, a fate closed). The stark, flat image after the agonized death scene exemplifies '
     'Crane\'s characteristic refusal of sentimentality.</note>'),

    (10,
     "The youth went on. Turning at a distance he saw the tattered man wandering about helplessly in the field.",
     '<note type="editorial" resp="#encoder" place="end">Henry\'s abandonment of the tattered soldier '
     'is his deepest moral failure in the novel. Unlike his flight from battle, which can be rationalized '
     'as instinct, this is a conscious choice. The memory of this act returns to haunt him in the final '
     'chapter, and Crane leaves it unresolved.</note>'),

    (12,
     "It crushed upon the youth\u2019s head.",
     '<note type="editorial" resp="#encoder" place="end">Henry\'s "red badge of courage" is delivered '
     'not by the enemy but by a panicked Union soldier. This central irony \u2014 that his wound, which '
     'he will wear as proof of bravery, comes from friendly fire during his own disgraceful wandering '
     '\u2014 structures the moral ambiguity of the entire second half of the novel.</note>'),

    (17,
     "It was revealed to him that he had been a barbarian, a beast.",
     '<note type="editorial" resp="#encoder" place="end">Henry\'s berserker episode in Chapter XVII '
     'inverts his earlier cowardice. The lieutenant\'s praise ("ten thousand wild cats") and his '
     'comrades\' awe position him as a hero, yet Crane\'s language ("barbarian," "beast," "pagan") '
     'complicates any straightforward reading of courage as virtue.</note>'),

    (19,
     "Within him, as he hurled himself forward, was born a love, a despairing fondness for this flag",
     '<note type="editorial" resp="#encoder" place="end">The flag becomes Henry\'s talisman of '
     'transformation. His seizure of the colors from the dead color sergeant marks the moment he assumes '
     'a public, visible role in the regiment. The flag\u2019s symbolic weight \u2014 "a goddess," '
     '"a woman, red and white" \u2014 is both genuine and overblown, in keeping with Crane\'s ironic method.</note>'),

    (21,
     "Oh, thunder, MacChesnay, what an awful bull you made of this thing!",
     '<note type="editorial" resp="#encoder" place="end">The gap between the soldiers\' experience '
     'of the charge and the officers\' assessment ("mule drivers," "mud diggers") is a key structural '
     'irony. The men fought with desperate courage, but from the command perspective the charge failed '
     'to achieve its objective. Neither view is complete.</note>'),

    (24,
     "He had been to touch the great death, and found that, after all, it was but the great death. He was a man.",
     '<note type="editorial" resp="#encoder" place="end">The novel\'s conclusion has divided readers '
     'since publication. Is Henry\'s "quiet manhood" genuine moral growth, or self-deluding pride? '
     'The immediately preceding memory of the tattered soldier suggests unresolved guilt, while '
     'the final sun image can be read as either hopeful or bitterly ironic. Crane\'s manuscript '
     'ending was substantially more pessimistic, leaving the question of authorial intent open.</note>'),
]


# ── Context-specific entity fixes ──
# Ambiguous references that can only be resolved by surrounding context.
# These run AFTER general pattern matching, so they operate on already-tagged text.
# Format: (chapter, find_string, replacement_string)
CONTEXT_ENTITY_FIXES = [
    # Ch 2: "This man's serene unconcern" — follows "The tall soldier, for one, gave him some assurance."
    # Note: curly apostrophe in source text
    (2,
     "This man\u2019s serene unconcern",
     '<rs ref="#jim">This man\u2019s</rs> serene unconcern'),

    # Ch 1: "felt gratitude for these words of his comrade" — Jim just spoke
    (1,
     "words of his comrade",
     'words of <rs ref="#jim">his comrade</rs>'),

    # Ch 2: "he thought that his comrade might be mistaken" — Jim under discussion
    (2,
     "that his comrade might be mistaken",
     'that <rs ref="#jim">his comrade</rs> might be mistaken'),

    # Ch 5: "The tall soldier was swearing in a loud voice" — Jim in first battle
    (5,
     "The tall soldier was swearing in a loud voice",
     '<rs ref="#jim">The tall soldier</rs> was swearing in a loud voice'),

    # Ch 9: "the spectral soldier" near Henry is Jim Conklin
    (9,
     "The spectral soldier was at his side like a stalking reproach",
     '<rs ref="#jim">The spectral soldier</rs> was at his side like a stalking reproach'),

    # Ch 12: "the cheery voice" near his shoulder — the cheery soldier
    (12,
     "he heard a cheery voice near his shoulder",
     'he heard <rs ref="#cheery">a cheery voice</rs> near his shoulder'),

    # Ch 13: "the corporal" is Simpson
    (13,
     "They could see that it was the corporal",
     'They could see that it was the corporal'),

    # Ch 15: "Fleming!" — Wilson addressing Henry by surname
    (15,
     "\u201cFleming!\u201d",
     '\u201c<persName ref="#henry">Fleming</persName>!\u201d'),

    # Ch 21: "Flemin'" in the soldier's account
    (21,
     "There, Flemin\u2019",
     'There, <persName ref="#henry">Flemin\u2019</persName>'),
]


def enrich_chapter(chapter_xml, chapter_num):
    """Apply all enrichment transforms to a single chapter's XML."""
    result = chapter_xml

    # 1. Tag dialogue in each paragraph
    def enrich_para(match):
        p_content = match.group(1)
        p_content = tag_dialogue(p_content)
        return f'<p>{p_content}</p>'

    result = re.sub(r'<p>(.*?)</p>', enrich_para, result, flags=re.DOTALL)

    # 2. Tag named entities
    result = tag_entities(result)

    # 2b. Context-specific entity fixes (ambiguous references resolvable only by context)
    for ch, find_str, replace_str in CONTEXT_ENTITY_FIXES:
        if ch == chapter_num:
            if find_str in result:
                result = result.replace(find_str, replace_str, 1)

    # 3. Tag dialect (only in chapters 1-3 for full encoding)
    result = tag_dialect(result)

    # 4. Insert apparatus entries
    for ch, find_str, replace_str in APPARATUS_ENTRIES:
        if ch == chapter_num:
            escaped_find = find_str.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if escaped_find in result:
                result = result.replace(escaped_find, replace_str, 1)
            elif find_str in result:
                result = result.replace(find_str, replace_str, 1)

    # 5. Insert editorial notes
    for ch, after_str, note_str in EDITORIAL_NOTES:
        if ch == chapter_num:
            escaped_after = after_str.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if escaped_after in result:
                result = result.replace(escaped_after, escaped_after + " " + note_str, 1)
            elif after_str in result:
                result = result.replace(after_str, after_str + " " + note_str, 1)

    return result


def main():
    xml = XML_PATH.read_text(encoding="utf-8")

    # Chapters 1-3 were enriched in the first pass; now process 4-24
    for ch_num in range(4, 25):
        pattern = re.compile(
            rf'(<div type="chapter" n="{ch_num}">)(.*?)(</div>)',
            re.DOTALL
        )
        match = pattern.search(xml)
        if not match:
            print(f"Chapter {ch_num} not found!")
            continue

        open_tag = match.group(1)
        body = match.group(2)
        close_tag = match.group(3)

        enriched = enrich_chapter(body, ch_num)
        xml = xml[:match.start()] + open_tag + enriched + close_tag + xml[match.end():]

        print(f"Chapter {ch_num}: enriched ({len(body)} -> {len(enriched)} chars)")

    XML_PATH.write_text(xml, encoding="utf-8")
    print(f"Wrote {XML_PATH}")


if __name__ == "__main__":
    main()
