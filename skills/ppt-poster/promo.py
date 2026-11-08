"""Editable A3 promotion poster (conference, workshop, seminar, call for papers) on the ppt-poster engine.

The layout follows real academic event posters:
- EMBO Workshop posters (meetings.embo.org): a scientific picture over the top half, title and "date | place",
  names in grid columns under small headings, a side column with the deadline, QR code and contact.
- ETH Zurich's poster and flyer templates (ethz.ch corporate design): a logo strip above the picture and the
  title on a solid "label" box that overlaps the picture's lower edge.
One accent colour, no icons, no rounded boxes; text blocks on a four-column grid, both columns end on one line.

Run this file to rebuild assets/promo-template.pptx, filled with an example for a fictional society: the
society, dates, fees and contacts are made up, example.org is the reserved example domain, and the cover is
a Gray-Scott reaction-diffusion simulation computed by pattern(). Exits 1 if the build fails a check.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from poster import HERE, PT, Figure, Poster, Section, Split, Table, Text, runs, spread

# A3 portrait. Prints at A2 or A1 by scaling: ISO sizes share one aspect ratio.
SIZE = dict(title=58, when=17, org=16, org_en=8.5, series=10, h2=13, h3=11, lead=12.5, body=10.5,
            table=10.5, caption=9, value=19)
M, G, GAP, FOOT = 15, 6, 9, 22  # margin, gutter, gap between sections, footer band (mm)
WHITE = "FFFFFF"


def pattern(path, w=640, h=456, steps=16000, seed=11):
    """Gray-Scott 'coral' growth (F .0545, k .062) from seeds at the upper right, stopped before it fills the
    frame so the lower left stays dark under the title label. Grey on near-black, like a micrograph."""
    rng = np.random.default_rng(seed)
    U, V = np.ones((h, w), np.float32), np.zeros((h, w), np.float32)
    for _ in range(9):
        y, x = rng.integers(15, h // 2), rng.integers(w * 5 // 10, w - 15)
        U[y - 4:y + 4, x - 4:x + 4], V[y - 4:y + 4, x - 4:x + 4] = .5, .25
    V += rng.random((h, w), dtype=np.float32) * .01

    def lap(Z):  # zero-flux edges, so growth does not wrap around
        P = np.pad(Z, 1, mode="edge")
        return P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] - 4 * Z

    for _ in range(steps):
        uvv = U * V * V
        U += .16 * lap(U) - uvv + .0545 * (1 - U)
        V += .08 * lap(V) + uvv - (.0545 + .062) * V
    g = np.clip((V / V.max() - .15) / .6, 0, 1)
    g = g * g * (3 - 2 * g)  # steeper edges, so the 3x upscale stays crisp
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w * 3, h * 3), Image.LANCZOS)
    lo, hi = np.array([17, 19, 22]), np.array([214, 217, 221])
    rgb = lo + (np.asarray(im, np.float32)[..., None] / 255) * (hi - lo)
    Image.fromarray(rgb.astype(np.uint8)).save(path, quality=90)


class Promo(Poster):
    """header() → hero() → main/side lists of items (Section, Text, Grid, Fact, Table, Figure) → footer() → save()."""

    def __init__(self, accent="B8361B", width=297, height=420, size=None, heading_font=None, **kw):
        super().__init__(accent=accent, width=width, height=height, size={**SIZE, **(size or {})}, heading_font=heading_font, **kw)
        self.main, self.side, self.foot, self.top = [], [], "", {}

    def header(self, org, org_en="", series="", logo=None):
        self.top = dict(org=org, org_en=org_en, series=series, logo=logo)

    def hero(self, image, title, when, height=None, box=None):
        """image: path or None (slot). title: lines joined by \\n, set on the label. when: 'date | place'."""
        self.cover_ = dict(image=image, title=title, when=when, height=height or self.H * .42, box=box)

    def footer(self, markup):
        self.foot = markup

    def _page(self):
        W, H, s = self.W, self.H, self.size
        unit = (W - 2 * M - 3 * G) / 4
        wide, side_x = 3 * unit + 2 * G, M + 3 * (unit + G)
        # Logo strip: optional logo, the organisation's name, the event series at the right.
        t, self.prefix, x = self.top, "머리 / ", M
        if t.get("logo"):
            lw = 15 * self.aspect(t["logo"])
            self.image(t["logo"], M, 9, lw, 15, name="로고")
            x += lw + 4
        h = self.text(x, 10, wide, [runs(t["org"], s["org"], "text", True)], line=1.15, name="단체")
        if t.get("org_en"):
            self.text(x, 10 + h + .3, wide, [runs(t["org_en"], s["org_en"], "muted")], name="영문 이름")
        if t.get("series"):  # bottom-aligned with the English name line
            sh = self.measure(self.text, 0, 0, unit, [runs(t["series"], s["series"], "muted")])
            eh = self.measure(self.text, 0, 0, wide, [runs(t["org_en"] or t["org"], s["org_en"], "muted")])
            self.text(side_x, 10 + h + .3 + eh - sh, unit, [runs(t["series"], s["series"], "muted")], align="r", name="행사")
        # Picture, then the label over its lower edge. The label's text lines up with the page margin.
        c, self.prefix = self.cover_, "표지 / "
        y0 = 30
        bottom = y0 + c["height"]
        crop = self.cover(c["image"], c["box"], (W - 2 * M) / c["height"]) if c["image"] else None
        self.image(c["image"], M, y0, W - 2 * M, c["height"], crop=crop, label="표지 그림", name="그림")
        pad, tw = 8, wide - 8
        title = [runs(line, s["title"], WHITE, True) for line in c["title"].split("\n")]
        th = self.measure(self.text, 0, 0, tw, title, line=1.1)
        wh = self.measure(self.text, 0, 0, tw, [runs(c["when"], s["when"], WHITE)])
        inset = pad - .17 * s["title"] * PT  # the first line's glyphs sit about .17 em below its box top
        lh = inset + th + 4 + wh + pad * .8
        ly = bottom - lh * .6
        self.rect(M - pad, ly, wide + pad, lh, fill="accent", name="이름표")
        self.text(M, ly + inset, tw, title, line=1.1, name="제목")
        self.text(M, ly + inset + th + 4, tw, [runs(c["when"], s["when"], WHITE)], name="일시와 장소")
        # Main and side columns end together above the footer.
        end, free = H - FOOT - 8, {}
        for name, items, x, w, y in (("본문", self.main, M, wide, ly + lh + 12), ("옆 단", self.side, side_x, unit, bottom + 10)):
            self.prefix = ""
            heights = [self.measure(item.draw, self, x, 0, w) for item in items]
            gap, free[name] = spread(heights, end - y, GAP)
            for item, ih in zip(items, heights):
                item.draw(self, x, y, w)
                y += ih + gap
        self.prefix = "바닥 / "
        self.rect(M, H - FOOT, W - 2 * M, .35, fill="rule", name="선")
        if self.foot:
            self.text(M, H - FOOT + 5, W - 2 * M, [runs(self.foot, s["caption"] + 1, "text")], name="주최")
        return free


class Grid:
    """Entries in grid columns, row by row: topics, sessions, speakers. Each entry is 'name\\nnote': the name
    bold, the note grey. With the default gap a three-column Grid in the main column lands on the page grid."""

    def __init__(self, items, cols=3, gap=G, row_gap=4):
        self.items, self.cols, self.gap, self.row_gap = items, cols, gap, row_gap

    def draw(self, P, x, y, w):
        cw, h = (w - self.gap * (self.cols - 1)) / self.cols, 0
        for r in range(0, len(self.items), self.cols):
            rh = 0
            for j, item in enumerate(self.items[r:r + self.cols]):
                name, *notes = item.split("\n")
                paras = [runs(name, P.size["h3"], "text", True)] + [runs(n, P.size["caption"], "muted") for n in notes]
                rh = max(rh, P.text(x + j * (cw + self.gap), y + h, cw, paras, line=1.25, name="항목"))
            h += rh + self.row_gap
        return h - self.row_gap


class Fact:
    """A small grey label over a large bold value: a deadline, a date, a fee."""

    def __init__(self, label, value, color="text"):
        self.label, self.value, self.color = label, value, color

    def draw(self, P, x, y, w):
        h = P.text(x, y, w, [runs(self.label, P.size["caption"], "muted")], name="항목")
        return h + .5 + P.text(x, y + h + .5, w, [runs(self.value, P.size["value"], self.color, True)], line=1.15, name="값")


def example():
    """assets/promo-template.pptx: a fictional society's spring meeting and call for abstracts."""
    cover = HERE / "assets/promo-cover.jpg"
    if not cover.exists():
        pattern(cover)
    P = Promo()
    P.header("한국연성물질학회", "The Korean Society of Soft Matter", "2027 춘계 학술대회")
    P.hero(cover, "스스로 무늬를\n만드는 물질", "2027년 4월 22일(목)–23일(금)   |   경기대학교 수원캠퍼스")
    P.main = [
        Text("물질은 누가 그리지 않아도 줄무늬와 반점을 만듭니다. 이번 학술대회는 반응-확산에서 액정 결함, "
             "고분자 자기 조립까지 자기 조직화를 실험·이론·계산으로 다룹니다.", "lead"),
        Section("발표 분야", [Grid(["반응-확산과 튜링 패턴\n화학 진동, 형태 형성 모델", "액정과 위상 결함\n결함 동역학, 광학 응용",
                                 "고분자 자기 조립\n블록 공중합체, 나노 패터닝", "콜로이드와 활성 물질\n집단 운동, 미세 유체",
                                 "생체 연성 물질\n세포막, 단백질 응집", "겔과 점탄성\n하이드로겔, 연성 고체 역학",
                                 "연성 전자 소자\n신축 전극, 섬유형 소자", "계산과 데이터\n분자 모의 계산, 기계 학습",
                                 "일반 세션\n연성 물질 전 분야"])]),
        Split([Section("등록", [Table([["구분", "사전 등록", "현장 등록"], ["정회원", "150,000원", "180,000원"],
                                      ["학생 회원", "70,000원", "90,000원"], ["비회원", "200,000원", "230,000원"]]),
                               Text("등록비에는 초록집과 점심 두 끼가 들어 있습니다.", "caption", "muted")])],
              [Section("발표 신청", [Text("초록은 A4 한 쪽입니다. 구두 발표와 포스터 발표 중 고르며, 학생 발표자 가운데 우수 발표상을 뽑습니다.", "body")])],
              gap=G, spans=[2, 1]),
    ]
    P.side = [
        Section("주요 일정", [Fact("초록 제출 마감", "3월 12일(금)", "accent"), Fact("채택 통보", "3월 26일(금)"),
                            Fact("사전 등록 마감", "4월 9일(금)")]),
        Section("초록 제출·등록", [Figure(None, aspect=1, max_w=32, label="QR 코드", align="l"), Text("example.org/kssm2027", "caption")]),
        Section("문의", [Text("학회 사무국\n02-000-0000\noffice@example.org", "caption")]),
    ]
    P.footer("**주최**  한국연성물질학회        **주관**  2027 춘계 학술대회 조직위원회")
    problems = P.save(HERE / "assets/promo-template.pptx")
    if "--keep-pdf" not in sys.argv:
        (HERE / "assets/promo-template.pdf").unlink()  # the PNG is the preview
    return problems


if __name__ == "__main__":
    sys.exit(1 if example() else 0)
