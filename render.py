#!/usr/bin/env python3
"""The World in One Page, 4 December 2026.

Renders a 1024x1024 newspaper front page summing up 4 December 2026 in
exactly 45 verified stories. Pure Python standard library + Pillow, no
network at render time, no timestamps, no randomness: the same fonts and
the same layout code always produce byte-identical output.

Fonts are DejaVu (serif for the masthead and lead headline, sans for the
rest), loaded from the system font directories with a graceful fallback
to Pillow's built-in bitmap font if DejaVu is missing.

Usage: python3 main.py
Writes entry.png to $MAKEFUN_OUTPUT_DIR, or ./out/entry.png when unset.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Page geometry and palette
# ---------------------------------------------------------------------------

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 24                      # content inset from the page edge
CONTENT_W = PAGE_W - 2 * MARGIN  # 976
COLUMNS = 4
GUTTER = 12
FOOTER_Y = 988
COLUMN_FLOOR = 976               # stories must end above this line

PAPER = (247, 243, 232)   # warm newsprint
INK = (17, 17, 17)        # near-black
RED = (172, 32, 32)       # section headers / kicker
GOLD = (201, 162, 52)     # "by the numbers" label
GREY = (105, 100, 90)     # footer
BAR = (15, 15, 15)        # numbers strip background
RULE = (17, 17, 17)

# ---------------------------------------------------------------------------
# Font loading. DejaVu ships with most Linux installs; if it is absent we
# fall back to Pillow's built-in bitmap font so the script still renders.
# ---------------------------------------------------------------------------

_SERIF_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
]
_SANS_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
_SANS_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def _load_font(candidates, size):
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default(size)


class Fonts:
    """All typefaces used on the page, created once."""

    def __init__(self):
        self.masthead = _load_font(_SERIF_CANDIDATES, 56)
        self.dateline = _load_font(_SANS_BOLD_CANDIDATES, 11)
        self.kicker = _load_font(_SANS_BOLD_CANDIDATES, 10)
        self.lead_head = _load_font(_SERIF_CANDIDATES, 30)
        self.lead_body = _load_font(_SANS_CANDIDATES, 15)
        self.strip_label = _load_font(_SANS_BOLD_CANDIDATES, 11)
        self.strip_item = _load_font(_SANS_CANDIDATES, 11)
        self.section = _load_font(_SANS_BOLD_CANDIDATES, 11)
        self.headline = _load_font(_SANS_BOLD_CANDIDATES, 12)
        self.body = _load_font(_SANS_CANDIDATES, 10)
        self.footer = _load_font(_SANS_CANDIDATES, 10)


# ---------------------------------------------------------------------------
# Text helpers: measuring and greedy word wrap using real font metrics.
# ---------------------------------------------------------------------------

def text_w(font, text):
    """Pixel width of `text` in `font` (no trailing space)."""
    return font.getlength(text)


def text_h(font, text="Ag"):
    """Pixel height of one line of `font` (ascent + descent)."""
    box = font.getbbox(text)
    return box[3] - box[1]


def wrap(font, text, max_w):
    """Greedy word wrap; returns a list of lines, each <= max_w wide.
    A single over-long word is placed on its own line rather than dropped.
    """
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if text_w(font, trial) <= max_w or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def draw_centered(draw, cx, y, text, font, fill):
    """Draw `text` centred on x=cx with its top at y. Returns its width."""
    w = text_w(font, text)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return w


# ---------------------------------------------------------------------------
# The 45 verified stories, transcribed from SOURCES.md.
# Headlines are set in caps; bodies keep every fact and figure as reported.
# ---------------------------------------------------------------------------

LEAD_HEADLINE = "KYIV MALL HIT AS STRIKES KILL FIVE"
LEAD_BODY = (
    "A Russian strike on a shopping mall in Kyiv killed five people on "
    "Thursday, Mayor Vitali Klitschko said, on the third straight day of "
    "deadly attacks on the Ukrainian capital. A missile hit the roof of "
    "the Oasis mall in Obolon, setting it on fire; at least 33 civilians "
    "have died in Ukraine over three days of strikes."
)

# Each entry: (section name, [(headline, body), ...])
SECTIONS = [
    ("UNITED STATES", [
        ("HUANG GRILLED OVER SPY FEARS",
         "Nvidia CEO Jensen Huang testified to the Senate Banking Committee "
         "on 3 December over his affair with an alleged Chinese spy and "
         "whether Nvidia chips reached China. Senators agreed to subpoena "
         "Commerce Secretary Lutnick if he skips a 17 December hearing."),
        ("DOJ SUBPOENAS NVIDIA",
         "US authorities sent subpoenas to Nvidia for help in criminal "
         "investigations into suspected smuggling of advanced AI chips to "
         "China. Nvidia is a witness, not a target; the probes concern "
         "Singapore-based Megaspeed and Super Micro products."),
        ("BIG TECH WARNS ON ENCRYPTION",
         "Eight major tech firms joined US agencies urging organisations "
         "worldwide to move to NIST post-quantum encryption standards. "
         "Bitcoin fell nearly 14% on 3 December, dragging the global "
         "crypto market value below $2 trillion."),
        ("JOBLESS CLAIMS AT 57-YEAR LOW",
         "US weekly jobless claims fell to about 181,000, the lowest in "
         "nearly 60 years, showing a resilient labour market ahead of "
         "Friday's November payrolls report."),
        ("TRUMP TO OPEN TSMC PLANT SITE",
         "President Trump will take part on Friday in the groundbreaking "
         "for TSMC's fifth fabrication plant in Phoenix, Arizona, and will "
         "deliver remarks at the Reagan National Defense Forum in "
         "California."),
        ("US MILITARY AID FOR SYRIA",
         "President Trump formally designated Syria as eligible to receive "
         "US military assistance and defence-related services."),
        ("FORT HOOD SHOOTER EXECUTION SET",
         "The execution of Fort Hood shooter Nidal Hasan by firing squad "
         "will take place at Fort Hood, Texas, on Saturday 5 December at "
         "1 p.m. CT, the Army said. It would be the first US military "
         "execution since 1961; Hasan has asked the Supreme Court to halt "
         "it."),
        ("SALESFORCE SLIDES AFTER EARNINGS",
         "Salesforce shares fell about 5% after its earnings, while C3.ai "
         "plunged more than 18% after hours as quarterly revenue fell 29% "
         "year on year to $53.2 million and it withdrew full-year "
         "guidance."),
        ("TRUMP SAYS FED CHAIR WARSH CALLED",
         "President Trump said on Thursday he received a phone call from "
         "Fed Chair Kevin Warsh, who called to say hello and tell him how "
         "well the economy was performing. November jobs data is due on "
         "Friday, ahead of the Fed's 8-9 December meeting."),
    ]),
    ("RUSSIA & UKRAINE", [
        ("STRIKES ON KYIV, KHARKIV KILL 14",
         "Russian attacks in Kyiv and Kharkiv killed 14 people, Ukrainian "
         "officials said, as Moscow intensified strikes on urban centres "
         "as the war approaches the five-year mark."),
        ("EU BOARDS SHADOW-FLEET TANKER",
         "An EU mission boarded a flagless 'shadow fleet' tanker in its "
         "first Indian Ocean operation; Spanish special forces confirmed "
         "the sanctioned vessel had no nationality, though it was allowed "
         "to sail on after inspection."),
        ("POLAND VOWS TO HONOUR NATO",
         "Poland's prime minister said Poland will honour its NATO "
         "obligations and wants allies to do the same."),
        ("A QUARTER OF RECRUITS ARE MINORS",
         "More than 25% of Russia's disruption recruits operating in "
         "Ukraine are minors, Kyiv says, describing how the recruitment "
         "works."),
        ("MOSCOW ACCUSES US OVER JOURNALIST",
         "Moscow accused US authorities of obstructing journalism after US "
         "Homeland Security detained a journalist for Russia's Channel "
         "One."),
        ("40-PLUS STRIKES ON ENERGY GRID",
         "Russia launched more than 40 targeted strikes on Ukraine's "
         "energy infrastructure in the first three days of winter, Energy "
         "Minister Denys Shmyhal said on 3 December, causing outages in "
         "six regions."),
    ]),
    ("CHINA", [
        ("KIM RETURNS HOME FROM CHINA",
         "North Korean leader Kim Jong Un returned home on Friday after "
         "his first state visit to China — the first by a North Korean "
         "leader since 1982 — and said the trip had advanced relations to "
         "a new stage."),
        ("KIM TOURS TIANJIN PORT AND DAIRY",
         "Before departing, Kim toured Tianjin Port and the Haihe Dairy "
         "smart factory, sampling milk and yoghurt, and earlier had tea "
         "and lunch with President Xi Jinping in Beijing."),
        ("CHINA DRAFTS ROBOT EMOTION RULES",
         "China proposed ethics rules to stop users forming emotional "
         "dependence on humanoid robots: a one-click function to switch "
         "off emotional modes, consent before intimate contact, and "
         "constant reminders that robots are machines. Consultation runs "
         "to 9 December."),
        ("CHINA TIGHTENS ROBOT EXPORTS",
         "China is tightening export controls on advanced robots, "
         "including certain humanoid and four-legged machines, citing "
         "national security. The rules take effect 29 December 2026 and "
         "require government licences."),
        ("CHINA FIRMS SHAPED CHIP RULES",
         "China's Alibaba and ByteDance had input into feedback given to "
         "the Trump administration on conditions for sales of Nvidia's "
         "H200 AI chips to China, a congressional committee said. Nearly "
         "900,000 Nvidia and AMD chips were approved for China from "
         "December 2025 to May 2026."),
        ("TAIWAN ACCUSES BEIJING OVER FRUIT",
         "Taiwan's ruling DPP lawmakers accused Beijing of using farm "
         "trade to interfere in domestic politics after China approved 40 "
         "more atemoya packagers from Taitung County, linking the move to "
         "opposing Taiwanese independence."),
    ]),
    ("INDONESIA", [
        ("PAPUA CLASHES KILL AT LEAST 38",
         "At least 38 people died in clashes in Indonesia's Papua region "
         "on 2 December, the government said, with 80 injured and 9,172 "
         "seeking refuge; local media put the toll at 53. Amnesty "
         "International urged authorities to act urgently."),
        ("PRABOWO ORDERS SECURITY RESTORED",
         "President Prabowo Subianto extended condolences to victims' "
         "relatives and ordered police and the military to restore "
         "security and prevent the conflict spreading. Rights body Komnas "
         "HAM put the total death toll at 11, including a policeman."),
        ("DANANTARA TO CUT STATE FIRMS",
         "Indonesia will close 1,000 state-owned enterprises and be left "
         "with about 70 by next year, President Prabowo said on 3 "
         "December. About 400 of 1,074 SOEs had already been dissolved."),
        ("NEW ASIA FORUM OPENS IN BALI",
         "The inaugural New Asia Forum runs 3-4 December at The Mulia in "
         "Nusa Dua, Bali, aiming to mobilise up to US$30 billion in "
         "investment. Leaders arriving include Sierra Leone's president "
         "and Bhutan's prime minister."),
        ("ENERGY SUBSIDY MAY TOP RP800TN",
         "Indonesia's 2026 energy subsidy bill could exceed Rp800 "
         "trillion due to global oil price hikes, according to the "
         "Ministry of Energy and Mineral Resources."),
        ("KAI READIES 58 TRAINS FOR NATARU",
         "PT Kereta Api Indonesia Bandung prepares 58 long-distance train "
         "journeys and 12,437 seats daily for the 18-day Christmas-New "
         "Year holiday from 17 December 2026 to 3 January 2027."),
    ]),
    ("EUROPE", [
        ("SPAIN SEEKS PROBE OF SANCHEZ",
         "Spain's Guardia Civil asked a National Court judge to open the "
         "way to a criminal investigation of caretaker PM Pedro Sanchez "
         "over an alleged network to derail court cases affecting his "
         "party and family. Its 154-page report lists 22 indications; he "
         "denies any involvement."),
        ("EU CHARGES META OVER SCAM ADS",
         "The European Commission preliminarily found on 3 December that "
         "Meta breached the Digital Services Act over scam ads on "
         "Facebook and Instagram: millions of deceptive ads generated "
         "billions of impressions, and nearly one in three ads on Meta in "
         "Europe points to a scam. A fine could reach 6% of turnover."),
        ("UK ASYLUM RULES 'COULD COST 1BN'",
         "The Refugee Council warned that new asylum rules proposed by "
         "Home Secretary Shabana Mahmood could cost taxpayers nearly "
         "£1 billion over 10 years."),
        ("AUDI, VW WEIGH $4BN US PLANT",
         "The supervisory boards of Audi and parent Volkswagen are set to "
         "meet next week to discuss the premium brand's controversial US "
         "factory plan: a $4 billion assembly plant in Georgia, to "
         "mitigate steep tariffs."),
        ("FRANCE POVERTY AT 30-YEAR HIGH",
         "Poverty in France holds at a three-decade high, affecting up to "
         "9.8 million people."),
        ("MAGNITUDE 5.5 QUAKE HITS TURKEY",
         "A magnitude 5.5 earthquake struck Turkey's Corum province, "
         "according to the country's disaster management authority."),
    ]),
    ("MIDDLE EAST", [
        ("GAZA STORM DROWNS FIVE-YEAR-OLD",
         "Heavy rain flooded Gaza, drowning five-year-old Samir Al-Najjar "
         "in a rainwater pond near Khan Younis and damaging more than "
         "20,000 tents sheltering displaced families. Flooding affected "
         "67 displacement sites and 4,902 families."),
        ("BENNETT COALITION BID COLLAPSES",
         "In Israel, Naftali Bennett rejected a coalition backed by Arab "
         "parties, triggering a split: all six members of his party "
         "defected to support Gadi Eisenkot, who is still trying to "
         "assemble a governing coalition as his deadline nears."),
        ("UAE QUITS THE QUAD ON SUDAN",
         "The United Arab Emirates announced its withdrawal from the "
         "international grouping working on the Sudan conflict, citing "
         "differences over the approach to peace. Sudan welcomed the "
         "move."),
        ("HOUTHI DEBRIS HITS RIYADH TOWER",
         "Debris from an intercepted Houthi cruise missile hit an office "
         "tower in Riyadh's Al-Olaya district early on 3 December, "
         "injuring four people — two Saudi citizens and two Egyptian "
         "nationals."),
        ("POPE CONDEMNS CHURCH ATTACKS",
         "The Pope condemned attacks on churches in the occupied West "
         "Bank after three Palestinian Christian churches were torched "
         "and vandalised, drawing condemnation and renewed scrutiny of "
         "settler violence."),
    ]),
    ("REST OF THE WORLD", [
        ("INDIA PASSES DELIMITATION BILL",
         "India's Parliament passed three bills on 3 December linking 33% "
         "reservation for women in the Lok Sabha and state assemblies to a "
         "fresh delimitation. The Rajya Sabha approved the Constitution "
         "(132nd Amendment) Bill 177-65; the Lok Sabha had cleared it "
         "363-166. The lower house ceiling rises to 850 seats."),
        ("UN WARNS FAMINE 'FLASHING RED'",
         "UN Secretary-General Antonio Guterres warned on 2 December that "
         "famine warning signs are flashing red in Somalia, South Sudan "
         "and Sudan, with a $2.8 billion funding gap. In Sudan, more than "
         "19 million people face acute food insecurity."),
        ("NEPAL FLOOD TOLL JUMPS TO 5,366",
         "Nepal declared 3,915 people missing after the August floods "
         "dead, so families can seek compensation, taking the disaster "
         "authority's toll to 5,366."),
        ("GUKESH DRAWS GAME 7",
         "Defending world champion D Gukesh drew game 7 of the FIDE World "
         "Championship in Geneva on 2 December, ending Javokhir "
         "Sindarov's two-game winning run after 48 moves. Sindarov leads "
         "4.5-2.5 at the halfway point of the 14-game match."),
        ("STRONGEST EL NINO TO PEAK",
         "The strongest El Nino since modern records began in 1950 is set "
         "to peak in December-January, the UN weather agency warned on "
         "3 December. Sea surface temperatures in the central equatorial "
         "Pacific are forecast to average 3.7°C above normal, and "
         "November was the first month ever more than 2°C above "
         "pre-industrial levels."),
        ("ROBOT SOLVES CUBE IN 0.081S",
         "Mitsubishi Electric's TOKUFASTbot Ver.2 solved a puzzle cube in "
         "0.081 seconds, a Guinness World Records title awarded on 26 "
         "November and announced on 1 December, beating the previous "
         "record of 0.103 seconds."),
    ]),
]

# "By the numbers" strip: (big figure, caption), from SOURCES.md.
NUMBERS = [
    ("33", "civilians killed in 3 days"),
    ("181,000", "jobless claims, 57-yr low"),
    ("$2.8bn", "Horn of Africa aid gap"),
    ("100,000", "humanoids China will build"),
    ("5,366", "Nepal flood death toll"),
    ("9,172", "sought refuge in Papua"),
    ("0.081s", "robot Rubik's Cube record"),
    ("3.7°C", "El Nino sea temp anomaly"),
]

MASTHEAD = "THE WORLD IN ONE PAGE"
DATELINE = (
    "FRIDAY, 4 DECEMBER 2026   |   45 STORIES FROM SEVEN REGIONS   |   "
    "ONE PAGE, THE WHOLE WORLD"
)
FOOTER = (
    "Sources: Reuters, AP, BBC, AFP, NYT, The Hindu, CNN, UN News, WMO, "
    "Amnesty International   |   Compiled 4 December 2026"
)

# ---------------------------------------------------------------------------
# Column layout. Stories flow in reading order down each column; a section
# header is never left stranded at the bottom of a column without its
# first story. If the stories overflow, bodies are shortened at a word
# boundary and the layout is retried with a smaller limit.
# ---------------------------------------------------------------------------

HEADLINE_LEADING = 14   # px between headline baselines
BODY_LEADING = 12       # px between body baselines
STORY_GAP = 5           # px after each story
SECTION_GAP = 15        # px taken by a section header + its rule


def col_width():
    return (CONTENT_W - GUTTER * (COLUMNS - 1)) // COLUMNS


def col_x(i):
    return MARGIN + i * (col_width() + GUTTER)


def shorten(body, limit):
    """Trim `body` to at most `limit` chars, at a word boundary."""
    if len(body) <= limit:
        return body
    cut = body[:limit].rsplit(" ", 1)[0]
    return cut + "..."


def _story_height(fonts, headline, body):
    """Height in px of one story block (headline + body + gap)."""
    hl = wrap(fonts.headline, headline, col_width())
    bl = wrap(fonts.body, body, col_width())
    return len(hl) * HEADLINE_LEADING + 2 + len(bl) * BODY_LEADING + STORY_GAP


def flow(fonts, body_limit, top):
    """Lay out all 44 section stories into columns.

    Returns a list of drawing instructions
    ("header", x, y, text) / ("story", x, y, headline_lines, body_lines)
    or None when the stories do not fit above COLUMN_FLOOR.
    """
    width = col_width()
    items = []
    col = 0
    y = top
    for section, stories in SECTIONS:
        first_h = _story_height(
            fonts, stories[0][0], shorten(stories[0][1], body_limit)
        )
        # Keep the header with its first story.
        if y + SECTION_GAP + first_h > COLUMN_FLOOR:
            col += 1
            y = top
            if col >= COLUMNS:
                return None
        items.append(("header", col_x(col), y, section))
        y += SECTION_GAP
        for headline, body in stories:
            text = shorten(body, body_limit)
            h = _story_height(fonts, headline, text)
            if y + h > COLUMN_FLOOR:
                col += 1
                y = top
                if col >= COLUMNS:
                    return None
                # The section header travels with the story it introduces.
                items.append(("header", col_x(col), y, section))
                y += SECTION_GAP
            hl = wrap(fonts.headline, headline, width)
            bl = wrap(fonts.body, text, width)
            items.append(("story", col_x(col), y, hl, bl))
            y += h
    return items


def fit_columns(fonts, top):
    """Try progressively shorter bodies until everything fits."""
    for limit in (150, 130, 115, 100, 90, 80, 70, 60, 50):
        items = flow(fonts, limit, top)
        if items is not None:
            return items, limit
    raise RuntimeError("stories do not fit even with minimal bodies")


# ---------------------------------------------------------------------------
# Page drawing, top to bottom: masthead, lead box, numbers strip, columns,
# footer. Every y position is computed from the font metrics above it, so
# nothing is positioned by magic numbers alone.
# ---------------------------------------------------------------------------

def draw_masthead(draw, fonts):
    """Masthead + dateline + double rule. Returns the y below the rules."""
    y = 26
    draw_centered(draw, PAGE_W // 2, y, MASTHEAD, fonts.masthead, INK)
    y += text_h(fonts.masthead) + 6
    draw_centered(draw, PAGE_W // 2, y, DATELINE, fonts.dateline, INK)
    y += text_h(fonts.dateline) + 8
    draw.line([(MARGIN, y), (PAGE_W - MARGIN, y)], fill=RULE, width=2)
    y += 4
    draw.line([(MARGIN, y), (PAGE_W - MARGIN, y)], fill=RULE, width=1)
    return y + 10


def draw_lead(draw, fonts, y0):
    """Lead story box. Returns the y below the box."""
    inner_x = MARGIN + 14
    inner_w = CONTENT_W - 28
    head_lines = wrap(fonts.lead_head, LEAD_HEADLINE, inner_w)
    body_lines = wrap(fonts.lead_body, LEAD_BODY, inner_w)
    box_h = (
        12
        + text_h(fonts.kicker)
        + 6
        + len(head_lines) * (text_h(fonts.lead_head) + 4)
        + 8
        + len(body_lines) * (text_h(fonts.lead_body) + 5)
        + 12
    )
    draw.rectangle(
        [MARGIN, y0, PAGE_W - MARGIN, y0 + box_h], outline=INK, width=2
    )
    y = y0 + 12
    draw.text((inner_x, y), "LEAD STORY", font=fonts.kicker, fill=RED)
    y += text_h(fonts.kicker) + 6
    for line in head_lines:
        draw.text((inner_x, y), line, font=fonts.lead_head, fill=INK)
        y += text_h(fonts.lead_head) + 4
    y += 8
    for line in body_lines:
        draw.text((inner_x, y), line, font=fonts.lead_body, fill=INK)
        y += text_h(fonts.lead_body) + 5
    return y0 + box_h


def draw_numbers_strip(draw, fonts, y0):
    """Dark 'By the numbers' strip with the 8 figures in two rows of 4.
    Returns the y below the strip."""
    strip_h = 46
    draw.rectangle(
        [MARGIN, y0, PAGE_W - MARGIN, y0 + strip_h], fill=BAR
    )
    label = "BY THE NUMBERS"
    label_w = text_w(fonts.strip_label, label)
    label_x = MARGIN + 12
    # Two rows of four figures each, centred in the space right of the label.
    area_x0 = label_x + label_w + 16
    area_x1 = PAGE_W - MARGIN - 8
    area_cx = (area_x0 + area_x1) // 2
    row_h = text_h(fonts.strip_item) + 3
    for row, group in enumerate((NUMBERS[:4], NUMBERS[4:])):
        parts = ["%s  %s" % (figure, caption) for figure, caption in group]
        line = "    |    ".join(parts)
        row_y = y0 + 6 + row * row_h
        draw_centered(draw, area_cx, row_y, line, fonts.strip_item, PAPER)
    # Label, vertically centred against the two rows.
    label_y = y0 + (strip_h - text_h(fonts.strip_label)) // 2
    draw.text((label_x, label_y), label, font=fonts.strip_label, fill=GOLD)
    return y0 + strip_h


def draw_columns(draw, fonts, items):
    """Draw the flowed section headers and stories."""
    width = col_width()
    for item in items:
        if item[0] == "header":
            _, x, y, section = item
            draw.text((x, y), section, font=fonts.section, fill=RED)
            draw.line(
                [(x, y + text_h(fonts.section) + 3),
                 (x + width, y + text_h(fonts.section) + 3)],
                fill=RED, width=1,
            )
        else:
            _, x, y, hl_lines, bl_lines = item
            yy = y
            for line in hl_lines:
                draw.text((x, yy), line, font=fonts.headline, fill=INK)
                yy += HEADLINE_LEADING
            yy += 2
            for line in bl_lines:
                draw.text((x, yy), line, font=fonts.body, fill=INK)
                yy += BODY_LEADING


def draw_footer(draw, fonts):
    # Hairline separating the columns from the source line, then the
    # footer itself, kept clear of the inner page border at y=1007.
    draw.line(
        [(MARGIN, FOOTER_Y - 6), (PAGE_W - MARGIN, FOOTER_Y - 6)],
        fill=GREY, width=1,
    )
    draw_centered(draw, PAGE_W // 2, FOOTER_Y, FOOTER, fonts.footer, GREY)


def render():
    """Build the whole page. Returns (image, body_limit_used)."""
    fonts = Fonts()
    image = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(image)
    # Double outer border.
    draw.rectangle([10, 10, PAGE_W - 11, PAGE_H - 11], outline=INK, width=2)
    draw.rectangle([16, 16, PAGE_W - 17, PAGE_H - 17], outline=INK, width=1)

    y = draw_masthead(draw, fonts)
    y = draw_lead(draw, fonts, y)
    y = draw_numbers_strip(draw, fonts, y + 8)
    items, limit = fit_columns(fonts, y + 10)
    draw_columns(draw, fonts, items)
    draw_footer(draw, fonts)
    return image, limit


def story_count():
    total = 1  # the lead story
    for _section, stories in SECTIONS:
        total += len(stories)
    return total


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.getcwd(), "out"
    )
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    image, limit = render()
    image.save(out_path, format="PNG")
    with open(out_path, "rb") as fh:
        data = fh.read()
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (out_path, len(data), digest))
    print("stories: %d (body limit %d chars)" % (story_count(), limit))
    if len(data) > 1024 * 1024:
        print("ERROR: PNG exceeds 1 MiB", file=sys.stderr)
        sys.exit(1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
