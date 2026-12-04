#!/usr/bin/env python3
"""Render the 4 December 2026 newspaper front page (1024x1024).

Draws "THE WORLD IN ONE PAGE": a masthead, a lead story box, a
"By the numbers" strip, and four columns carrying exactly 45 verified
stories grouped by region. Everything is drawn with Pillow on this
machine; the graded entry ships only the finished PNG (see main.py).

Usage:
    python3 render.py [output-path]     # default: entry.png next to this file
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
PAPER = (248, 244, 236)
INK = (17, 17, 17)
RED = (163, 18, 18)
GOLD = (212, 175, 55)
RULE = (60, 60, 60)
MUTED = (90, 85, 75)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

# ---------------------------------------------------------------- data

LEAD_HEADLINE = "KYIV MALL HIT AS STRIKES KILL FIVE"
LEAD_BODY = (
    "A Russian strike on a shopping mall in Kyiv killed five people on "
    "Thursday, Mayor Vitali Klitschko said, on the third straight day of "
    "deadly attacks on the Ukrainian capital. A missile hit the roof of "
    "the Oasis mall in Obolon, setting it on fire; at least 33 civilians "
    "have died in Ukraine over three days of strikes."
)

NUMBERS = [
    ("33", "civilians killed in 3 days"),
    ("181,000", "jobless claims, 57-yr low"),
    ("$2.8bn", "Horn of Africa aid gap"),
    ("100,000", "humanoids China will build"),
    ("5,366", "Nepal flood death toll"),
    ("9,172", "sought refuge in Papua"),
    ("0.081s", "robot Rubik's Cube record"),
    ("3.7\u00b0C", "El Ni\u00f1o sea temp anomaly"),
]

# (section, headline, body) — 44 stories; the lead above makes 45.
STORIES = [
    ("UNITED STATES",
     "Huang grilled by Senate over China spy fears",
     "Nvidia CEO Jensen Huang testified before the Senate Banking "
     "Committee on 3 December over his affair with an alleged Chinese spy "
     "and whether Nvidia chips reached China."),
    ("UNITED STATES",
     "DOJ subpoenas Nvidia in chip-smuggling probes",
     "US authorities sent subpoenas to Nvidia for help in criminal probes "
     "into suspected smuggling of advanced AI chips to China; Nvidia is "
     "a witness, not a target."),
    ("UNITED STATES",
     "Big Tech warns on encryption; crypto plunges",
     "Eight major tech firms joined US agencies urging a move to NIST "
     "post-quantum encryption standards. Bitcoin fell nearly 14% on "
     "3 December."),
    ("UNITED STATES",
     "Jobless claims at 57-and-a-half-year low",
     "US weekly jobless claims fell to about 181,000, the lowest in "
     "nearly 60 years, ahead of Friday's November payrolls report."),
    ("UNITED STATES",
     "Trump to break ground at TSMC Phoenix plant",
     "President Donald Trump will take part on Friday in the "
     "groundbreaking for TSMC's fifth fabrication plant in Phoenix, "
     "Arizona."),
    ("UNITED STATES",
     "Trump makes Syria eligible for US military aid",
     "President Trump formally designated Syria as eligible to receive "
     "US military assistance and defence-related services."),
    ("UNITED STATES",
     "Fort Hood shooter execution set for 5 December",
     "The execution of Fort Hood shooter Nidal Hasan by firing squad will "
     "take place at Fort Hood, Texas, on Saturday 5 December at 1 p.m. CT."),
    ("UNITED STATES",
     "Salesforce slides after earnings",
     "Salesforce shares fell about 5% after its earnings, while C3.ai "
     "plunged more than 18% after hours as revenue fell 29% to "
     "$53.2 million."),
    ("UNITED STATES",
     "Trump says Fed Chair Warsh called him",
     "President Trump said he received a phone call from Fed Chair Kevin "
     "Warsh, who called to say hello and tell him how well the economy "
     "was performing."),
    ("RUSSIA & UKRAINE",
     "Strikes on Kyiv and Kharkiv kill 14",
     "Russian attacks in Kyiv and Kharkiv killed 14 people, Ukrainian "
     "officials said, as Moscow intensified strikes on urban centres."),
    ("RUSSIA & UKRAINE",
     "EU boards flagless 'shadow fleet' tanker",
     "An EU mission boarded a flagless 'shadow fleet' tanker in its "
     "first Indian Ocean operation; Spanish special forces confirmed the "
     "sanctioned vessel had no nationality."),
    ("RUSSIA & UKRAINE",
     "Poland vows to honour NATO duties",
     "Poland's prime minister said Poland will honour its NATO "
     "obligations and wants allies to do the same."),
    ("RUSSIA & UKRAINE",
     "A quarter of Russia's disruption recruits are minors",
     "More than 25% of Russia's disruption recruits operating in Ukraine "
     "are minors, Kyiv says."),
    ("RUSSIA & UKRAINE",
     "Moscow accuses US of obstructing journalism",
     "Moscow accused US authorities of obstructing journalism after US "
     "Homeland Security detained a journalist for Russia's Channel One."),
    ("RUSSIA & UKRAINE",
     "40-plus strikes on Ukraine's energy grid",
     "Russia launched more than 40 targeted strikes on Ukraine's energy "
     "infrastructure in the first three days of winter, Energy Minister "
     "Denys Shmyhal said."),
    ("CHINA",
     "Kim returns home after first state visit to China",
     "North Korean leader Kim Jong Un returned home on Friday after "
     "concluding his first state visit to China \u2014 the first by a "
     "North Korean leader since 1982."),
    ("CHINA",
     "Kim tours Tianjin port and dairy plant",
     "Before departing, Kim toured Tianjin Port and the Haihe Dairy smart "
     "factory, sampling milk and yoghurt, and had tea and lunch with "
     "President Xi Jinping."),
    ("CHINA",
     "China drafts robot 'emotions kill switch' rules",
     "China proposed ethics rules to stop users forming emotional "
     "dependence on humanoid robots: a one-click switch to turn off "
     "emotional modes."),
    ("CHINA",
     "China tightens robot export controls",
     "China is tightening export controls on advanced robots, including "
     "certain humanoid and four-legged machines, citing national "
     "security."),
    ("CHINA",
     "Alibaba, ByteDance shaped US chip-sale rules",
     "China's Alibaba and ByteDance had input into feedback given to the "
     "Trump administration on conditions for sales of Nvidia's H200 AI "
     "chips to China."),
    ("CHINA",
     "Taiwan accuses Beijing over fruit trade",
     "Taiwan's ruling DPP lawmakers accused Beijing of using agricultural "
     "trade to interfere in domestic politics after China approved 40 "
     "additional atemoya packagers."),
    ("INDONESIA",
     "Papua clashes kill at least 38",
     "At least 38 people died during clashes in Indonesia's Papua region "
     "on 2 December, the government said, with 80 injured and 9,172 "
     "seeking refuge."),
    ("INDONESIA",
     "Prabowo orders security restored in Papua",
     "President Prabowo Subianto extended condolences to victims' "
     "relatives and ordered police and the military to restore security."),
    ("INDONESIA",
     "Danantara to cut state firms to 70",
     "Indonesia will close 1,000 state-owned enterprises and be left "
     "with about 70 by next year, President Prabowo said on 3 December."),
    ("INDONESIA",
     "New Asia Forum opens in Bali",
     "The inaugural New Asia Forum runs 3\u20134 December at The Mulia in "
     "Nusa Dua, Bali, aiming to mobilise up to US$30 billion in "
     "investment."),
    ("INDONESIA",
     "Energy subsidy bill may pass Rp800 trillion",
     "Indonesia's 2026 energy subsidy bill could exceed Rp800 trillion "
     "due to global oil price hikes, the energy ministry said."),
    ("INDONESIA",
     "KAI readies 58 trains a day for Nataru",
     "PT Kereta Api Indonesia Bandung prepares 58 long-distance train "
     "journeys and 12,437 seats daily for the Christmas\u2013New Year "
     "holiday period."),
    ("EUROPE",
     "Guardia Civil seeks probe of Sanchez",
     "Spain's Guardia Civil asked a National Court judge to open the way "
     "to a criminal investigation of caretaker Prime Minister Pedro "
     "Sanchez."),
    ("EUROPE",
     "EU charges Meta over scam ads",
     "The European Commission preliminarily found that Meta breached the "
     "Digital Services Act by failing to protect users from scam ads."),
    ("EUROPE",
     "UK asylum rules 'could cost \u00a31bn'",
     "The Refugee Council warned that new asylum rules proposed by Home "
     "Secretary Shabana Mahmood could cost taxpayers nearly \u00a31 "
     "billion over 10 years."),
    ("EUROPE",
     "Audi, VW weigh $4bn US plant",
     "The supervisory boards of Audi and parent Volkswagen are scheduled "
     "to meet next week to discuss a $4 billion assembly plant in "
     "Georgia."),
    ("EUROPE",
     "Poverty in France at three-decade high",
     "Poverty in France holds at a three-decade high, affecting up to "
     "9.8 million people."),
    ("EUROPE",
     "Magnitude 5.5 quake hits Turkey",
     "A magnitude 5.5 earthquake struck Turkey's Corum province, "
     "according to the country's disaster management authority."),
    ("MIDDLE EAST",
     "Gaza storm drowns five-year-old",
     "Heavy rain flooded Gaza, drowning five-year-old Samir Al-Najjar in "
     "a rainwater pond near Khan Younis and damaging more than 20,000 "
     "tents."),
    ("MIDDLE EAST",
     "Bennett coalition bid collapses",
     "In Israel, Naftali Bennett rejected a coalition backed by Arab "
     "parties, triggering a split as all six members of his party "
     "defected."),
    ("MIDDLE EAST",
     "UAE quits the Quad on Sudan",
     "The United Arab Emirates announced its withdrawal from the "
     "international grouping working on the Sudan conflict, citing "
     "differences over the approach to peace."),
    ("MIDDLE EAST",
     "Houthi missile debris hits Riyadh tower",
     "Debris from an intercepted Houthi cruise missile hit an office "
     "tower in Riyadh's Al-Olaya district early on 3 December, injuring "
     "four people."),
    ("MIDDLE EAST",
     "Pope condemns attacks on West Bank churches",
     "The Pope condemned attacks on churches in the occupied West Bank "
     "after three Palestinian Christian churches were torched and "
     "vandalised."),
    ("REST OF THE WORLD",
     "India passes delimitation and women's quota bills",
     "India's Parliament passed three bills on 3 December linking 33% "
     "reservation for women in the Lok Sabha and state assemblies to a "
     "fresh delimitation."),
    ("REST OF THE WORLD",
     "UN warns famine 'flashing red' in Horn of Africa",
     "UN Secretary-General Antonio Guterres warned on 2 December that "
     "famine warning signs are flashing red in Somalia, South Sudan and "
     "Sudan."),
    ("REST OF THE WORLD",
     "Nepal flood toll jumps to 5,366",
     "Nepal declared 3,915 people missing after the August floods dead, "
     "taking the disaster authority's toll to 5,366."),
    ("REST OF THE WORLD",
     "Gukesh draws game 7, trails 4.5-2.5",
     "Defending world champion D Gukesh drew game 7 of the FIDE World "
     "Championship in Geneva on 2 December; Sindarov leads 4.5-2.5."),
    ("REST OF THE WORLD",
     "Strongest El Nino on record to peak",
     "The strongest El Nino since modern records began in 1950 is set "
     "to peak in December-January, the UN weather agency warned."),
    ("REST OF THE WORLD",
     "Robot solves Rubik's Cube in 0.081 seconds",
     "Mitsubishi Electric's TOKUFASTbot Ver.2 solved a puzzle cube in "
     "0.081 seconds, a Guinness World Records title awarded on "
     "26 November."),
]

FOOTER = (
    "Sources: Reuters, AP, BBC, AFP, NYT, The Hindu, CNN, UN News, WMO, "
    "Amnesty International   |   Compiled 4 December 2026"
)

# ---------------------------------------------------------------- helpers


def font(path, size):
    return ImageFont.truetype(path, int(round(size)))


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines fitting ``width``."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def text_h(draw, lines, fnt, leading):
    if not lines:
        return 0
    return len(lines) * leading


# ---------------------------------------------------------------- layout

MARGIN = 24
GUTTER = 14
COLS = 4
COL_W = (PAGE_W - 2 * MARGIN - (COLS - 1) * GUTTER) // COLS


def col_x(i):
    return MARGIN + i * (COL_W + GUTTER)


def fit_lines(draw, text, fnt, width, max_lines):
    """Wrap text to at most ``max_lines`` lines, ending with an ellipsis
    when the text is cut short."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) <= max_lines:
        return lines
    kept = lines[:max_lines]
    last = kept[-1]
    while last and draw.textlength(last + "\u2026", font=fnt) > width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    kept[-1] = last + "\u2026"
    return kept


def measure_story(draw, story, scale):
    """Height in px of one story item at the given type scale."""
    _, headline, body = story
    head_f = font(SERIF_BOLD, 12.5 * scale)
    body_f = font(SERIF, 10.5 * scale)
    head_lines = wrap(draw, headline.upper(), head_f, COL_W)
    body_lines = fit_lines(draw, body, body_f, COL_W, 2)
    return (
        text_h(draw, head_lines, head_f, int(15 * scale))
        + 2
        + text_h(draw, body_lines, body_f, int(13 * scale))
        + int(6 * scale)
    )


def measure_header(scale):
    return int(20 * scale)


def plan_columns(draw, top, bottom, scale):
    """Flow sections across 4 columns.

    Returns a list of placements (col_index, kind, story_or_section, y)
    or None when the content does not fit in four columns.
    """
    placements = []
    col = 0
    y = top
    section = None
    for story in STORIES:
        if story[0] != section:
            section = story[0]
            header_h = measure_header(scale)
            if y + header_h > bottom:
                col += 1
                y = top
                if col >= COLS:
                    return None
            placements.append((col, "header", section, y))
            y += header_h
        item_h = measure_story(draw, story, scale)
        if y + item_h > bottom:
            # Drop an orphaned section header left at the foot of this
            # column before moving on; it will be redrawn up top.
            if placements and placements[-1][1] == "header" \
                    and placements[-1][0] == col:
                placements.pop()
                y -= measure_header(scale)
            col += 1
            y = top
            if col >= COLS:
                return None
            placements.append((col, "header", section, y))
            y += measure_header(scale)
            if y + item_h > bottom:
                return None
        placements.append((col, "item", story, y))
        y += item_h
    return placements


# ---------------------------------------------------------------- drawing


def draw_masthead(draw):
    title_f = font(SERIF_BOLD, 54)
    sub_f = font(SANS_BOLD, 12)
    title = "THE WORLD IN ONE PAGE"
    tw = draw.textlength(title, font=title_f)
    draw.text(((PAGE_W - tw) / 2, 22), title, font=title_f, fill=INK)
    sub = ("FRIDAY, 4 DECEMBER 2026    |    45 STORIES FROM SEVEN REGIONS"
           "    |    ONE PAGE, THE WHOLE WORLD")
    sw = draw.textlength(sub, font=sub_f)
    draw.text(((PAGE_W - sw) / 2, 86), sub, font=sub_f, fill=INK)
    draw.line([(MARGIN, 108), (PAGE_W - MARGIN, 108)], fill=INK, width=3)
    draw.line([(MARGIN, 112), (PAGE_W - MARGIN, 112)], fill=INK, width=1)
    return 120


def draw_lead(draw, y):
    box_h = 112
    x0, x1 = MARGIN, PAGE_W - MARGIN
    draw.rectangle([x0, y, x1, y + box_h], outline=INK, width=2)
    label_f = font(SANS_BOLD, 12)
    draw.text((x0 + 14, y + 8), "LEAD STORY", font=label_f, fill=RED)
    head_f = font(SERIF_BOLD, 26)
    draw.text((x0 + 14, y + 26), LEAD_HEADLINE, font=head_f, fill=INK)
    body_f = font(SERIF, 13)
    lines = wrap(draw, LEAD_BODY, body_f, x1 - x0 - 28)
    ly = y + 56
    for line in lines[:3]:
        draw.text((x0 + 14, ly), line, font=body_f, fill=INK)
        ly += 16
    return y + box_h + 8


def draw_numbers(draw, y):
    strip_h = 46
    x0, x1 = MARGIN, PAGE_W - MARGIN
    draw.rectangle([x0, y, x1, y + strip_h], fill=(12, 12, 12))
    label_f = font(SANS_BOLD, 11)
    draw.text((x0 + 12, y + 14), "BY THE", font=label_f, fill=GOLD)
    draw.text((x0 + 12, y + 27), "NUMBERS", font=label_f, fill=GOLD)
    num_f = font(SANS_BOLD, 12)
    txt_f = font(SANS, 10.5)
    cell_w = (x1 - x0 - 110) // 4
    for i, (num, label) in enumerate(NUMBERS):
        row, c = divmod(i, 4)
        cx = x0 + 110 + c * cell_w
        cy = y + 5 + row * 21
        draw.text((cx, cy), num, font=num_f, fill=(255, 255, 255))
        nw = draw.textlength(num, font=num_f)
        draw.text((cx + nw + 6, cy + 1), label, font=txt_f,
                  fill=(220, 220, 220))
    return y + strip_h + 8


def draw_body(draw, placements, scale):
    head_f = font(SERIF_BOLD, 12.5 * scale)
    body_f = font(SERIF, 10.5 * scale)
    sect_f = font(SANS_BOLD, 11.5 * scale)
    for col, kind, payload, y in placements:
        x = col_x(col)
        if kind == "header":
            draw.text((x, y), payload, font=sect_f, fill=RED)
            draw.line([(x, y + int(17 * scale)),
                       (x + COL_W, y + int(17 * scale))], fill=RED, width=1)
        else:
            _, headline, body = payload
            lines = wrap(draw, headline.upper(), head_f, COL_W)
            ly = y
            for line in lines:
                draw.text((x, ly), line, font=head_f, fill=INK)
                ly += int(15 * scale)
            ly += 2
            for line in fit_lines(draw, body, body_f, COL_W, 2):
                draw.text((x, ly), line, font=body_f, fill=(40, 40, 40))
                ly += int(13 * scale)


def draw_footer(draw):
    foot_f = font(SANS, 10.5)
    y = PAGE_H - 34
    draw.line([(MARGIN, y), (PAGE_W - MARGIN, y)], fill=RULE, width=1)
    fw = draw.textlength(FOOTER, font=foot_f)
    draw.text(((PAGE_W - fw) / 2, y + 7), FOOTER, font=foot_f, fill=MUTED)


def render(path):
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, PAGE_W - 11, PAGE_H - 11], outline=INK, width=2)
    draw.rectangle([14, 14, PAGE_W - 15, PAGE_H - 15], outline=RULE, width=1)

    y = draw_masthead(draw)
    y = draw_lead(draw, y)
    body_top = draw_numbers(draw, y)
    body_bottom = PAGE_H - 44

    placements = None
    used_scale = None
    for scale in (1.0, 0.96, 0.92, 0.88, 0.84, 0.80, 0.76, 0.72, 0.70):
        candidate = plan_columns(draw, body_top, body_bottom, scale)
        if candidate is not None:
            placements, used_scale = candidate, scale
            break
    if placements is None:
        raise SystemExit("content does not fit in four columns")

    draw_body(draw, placements, used_scale)
    draw_footer(draw)
    img.save(path, "PNG", optimize=True)
    print("rendered %s (%d bytes) at scale %.2f, %d stories + lead = %d"
          % (path, os.path.getsize(path), used_scale, len(STORIES),
             len(STORIES) + 1))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render(out)
