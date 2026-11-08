---
name: ppt-poster
description: 이 저장소(tasks/)의 발표·실험 내용을 학회·학술제 연구 포스터 한 장(A1 세로, 594×841 mm)으로 만들고, 학술대회·세미나·워크숍 홍보 포스터(A3 세로)도 만든다. PowerPoint에서 바로 고칠 수 있는 PPTX(글상자·선·그림·표가 모두 네이티브)와 PDF·PNG 미리보기를 만들고, 단 넘침과 렌더된 글 넘침을 검사한다. 슬라이드 덱은 ppt-maker를 쓴다.
---

# 연구 포스터 (`ppt-poster`)

포스터는 덱과 별개의 한 장짜리 산출물이다. 내용은 그 task의 `slides.md`·`plan/`·`sources/`에서만 가져오고, 덱 빌드(`pptgen build`)와 섞지 않는다. 결과물은 사용자가 PowerPoint에서 직접 고치는 PPTX다.

## 생김새의 기준

실제 대학·학회 템플릿을 따른다.
- [Gemini](https://github.com/anishathalye/gemini): MIT·Stanford·Michigan 등이 포크해 쓰는 beamerposter 테마다.
- [Heriot-Watt 세로형 포크](https://github.com/ishalyminov/gemini_portrait)
- [Loughborough 대학 A1 PowerPoint 템플릿](https://www.lboro.ac.uk/services/creative-print/print-post/poster-templates/)
- [Purrington의 포스터 조언](https://colinpurrington.com/tips/poster-design/)

이 기준에서 나온 규칙은 다음과 같다.

- **머리:** 연한 회색 띠에 제목·부제·저자(위첨자 소속)·소속을 두고, 로고(87 mm)는 오른쪽에 둔다. 로고 아래에는 단체 이름 한 줄(`logo_note`)을 둘 수 있다. 단계 표시 단추나 영문 꼬리표는 넣지 않는다.
- **본문 격자:** 같은 폭의 단이 있는 격자를 쓴다(기본 3단). 위쪽 블록이 두 단에 걸쳐도 아래 `Split`은 격자에 맞는다.
- **섹션:** 강조색 명조 제목(나눔명조 ExtraBold)과 가는 검은 선만 쓴다. 상자·둥근 칸·배경색 칸·아이콘·큰 숫자 타일·번호 원은 쓰지 않는다. 섹션은 여백으로 나눈다.
- **색:** 강조색은 하나만 쓴다(기본 KGU Blue `#003876`). 글은 거의 검정, 설명은 회색이다. 로고 색은 로고에만 둔다.
- **표:** booktabs 형식이다(위·아래 굵은 선, 머리 아래 가는 선, 칠하지 않음). 섹션이 표로 시작하면 위 굵은 선을 빼서 선이 겹치지 않게 한다.
- **그림:** 테두리를 두르지 않는다. PNG의 흰 여백은 PowerPoint 자르기로 걷어 그림이 단 가장자리에 맞게 한다.
- **글:** 모든 걸 밝히려 하지 않는다. 참고문헌 목록, "결과 미포함" 같은 고지, 바닥 띠는 넣지 않는다. 빌려 온 사진·그림·수치에만 짧게 저자-연도를 단다.
- **단 끝:** 모든 단은 한 줄에서 끝난다. 남는 공간은 섹션 간격으로 나눈다(`STRETCH`). 한 단어만 남은 마지막 줄은 빌드가 알려 주며, 문장을 고쳐 없앤다.

## 파일

| 파일 | 역할 |
| --- | --- |
| `poster.py` | `Poster`와 부품. 배치(머리 → 격자 단 → 섹션) 뒤 PPTX를 쓰고, LibreOffice로 PDF·PNG를 만들어 검사한다. 직접 실행하면 빈 템플릿을 다시 만든다 |
| `assets/poster-template.pptx` · `.png` | 빈 템플릿. 부품이 한 번씩 들어 있고 그림 자리는 점선 상자다. 사용자는 이 파일을 복사해 PowerPoint에서 채운다 |
| `assets/logo.svg` | 경기대학교 EoN 동아리 로고 |
| `promo.py` · `assets/promo-template.pptx` · `.png` · `promo-cover.jpg` | 홍보 포스터. 아래 [홍보 포스터](#홍보-포스터) |

사례(git 제외):
- `tasks/261102-nano-organics-anatomy/poster/make_poster.py`: 실험 설계. 공정 해부도를 `Steps`로 넣었다.
- `tasks/261108-samsung-semiconductor/poster/make_poster.py`: 배포용 예시. 산업 개관 포스터로, 사진 줄·표·실측 막대 그래프·공정 단면도를 넣었고 이름은 홍길동·전우치 자리표시다.

## 두 가지 쓰는 법

- **사용자가 PowerPoint에서 고친다.** `poster-template.pptx`나 완성된 포스터 PPTX를 복사해 글과 그림을 바꾼다. 도형 이름(선택 창)은 `가설 / 목록` 꼴이라 섹션별로 찾을 수 있다. 글이 늘어도 아래 상자가 밀리지 않으므로, 넘치면 글을 줄이거나 상자를 옮긴다.
- **에이전트가 만든다.** `tasks/<task>/poster/make_poster.py`에 내용을 쓰고 실행한다. 에이전트는 결과 PPTX를 직접 고치지 않고 이 스크립트를 고쳐 다시 만든다. 사용자가 PPTX를 손으로 고쳤다면 스크립트를 다시 돌릴 때 그 수정이 덮이므로, 먼저 사용자에게 묻는다.

## 작업 순서 (에이전트)

1. **내용 고르기.** 덱을 옮기지 않고 줄인다. 섹션마다 한 가지만 말하고 한두 줄 불릿으로 쓴다(분량 기준: 서론 200단어, 방법·결과 각 250단어 이내, 전체 500단어 안팎). 결과가 없으면 표 제목에 "예측"을 쓴다. 고지문은 따로 달지 않는다.
2. **스크립트 쓰기.** 첫 사례를 본떠 다음 순서로 쓴다.
   1. `Poster()`
   2. `masthead(title, subtitle, authors="이름^1^ · 이름^2^", affil="^1^소속   ^2^소속", logo, logo_note="학술동아리 **EoN**")`
   3. `columns(1, 2)`
   4. `col.section(제목, [부품…])`
   5. `col.add(Split([Section…], [Section…]))`
   6. `save(<task>/<YYYYMMDD>_<제목>_포스터_A1.pptx)`
3. **그림.** `../figures/`의 PNG를 쓴다. 사진은 원본과 픽셀 상자를 넘기면 PowerPoint 자르기로 들어가서 사용자가 다시 자를 수 있다. 실제 인쇄 폭에서 150 dpi 미만이면 빌드가 실패한다.
4. **빌드.** `uv run python tasks/<task>/poster/make_poster.py`를 실행한다.
   - 단마다 남은 mm와 한 단어 마지막 줄을 출력한다.
   - 다음 경우 exit 1이다: 단 넘침, 렌더된 글이 상자를 넘음, 낮은 dpi, PDF 2쪽 이상.
   - 단 끝이 맞지 않으면 섹션을 옮기거나 `Figure(max_h=, max_w=)`·`Steps(widths=)`를 조절한다. 넘쳤다고 글자 크기부터 줄이지 않는다.
5. **검수.** PNG 전체를 본 뒤 `pdftoppm -r 150`으로 확대해 본다. 수치가 원자료와 같은지 확인하고, 수치를 바꿀 때는 덱 노트의 근거 문장을 다시 읽는다.
6. **기록.** task `plan/revisions.md`에 R 항목으로 남긴다.

## 부품

| 부품 | 쓰임 |
| --- | --- |
| `Text(글, size="lead", bold=)`, `Bullets`, `Heading(제목, 덧말)` | 본문, 강조색 네모 불릿, 굵은 소제목. `**굵게**`, `^위첨자^` |
| `Figure(path, 설명, max_w=, max_h=, box=)` | 그림 하나, 가운데, 설명도 가운데. `path=None`이면 점선 자리 |
| `Photos([(path, "이름\n출처", (x0, y0, x1, y1))])` | 같은 비율(기본 2:1)로 자른 사진 줄. 설명 첫 줄은 검정, 다음 줄은 회색 |
| `Steps([(path, 설명[, 불릿])], start=, widths=, align=)` | 번호 붙은 공정 그림 한 줄. `align=False`면 설명이 각 그림 바로 아래 |
| `Table(rows, mark=[행], caption=)` | 네이티브 booktabs 표. `mark` 행은 강조색 굵게 |
| `Split([Section…], [Section…])` | 넓은 단 안의 격자 2열. 짧은 쪽은 섹션 간격을 늘려 끝을 맞춘다 |

## 크기와 측정

- **글자 크기:** Editage 기준을 이 템플릿 값으로 옮기면 다음과 같다. 바꿀 때는 `SIZE`만 고친다.
  - 제목 50~100 pt → 80
  - 저자 40~60 pt → 34
  - 그림·표 글자 25~30 pt → 표 20·본문 22. A1 3분할 단에 한 줄 24자 안팎이 들어가도록 낮췄다.
- **판형:** `Poster(width=, height=)`로 바꾼다. A0은 841×1189 mm다.
- **글꼴:**
  - 본문·제목·표는 Noto Sans KR, 섹션 제목만 나눔명조 ExtraBold(`NanumMyeongjoExtraBold`)다. 사용자가 첫 포스터를 Google Slides에서 고치며 고른 조합이고, 두 이름은 Google Slides에 있는 이름 그대로다.
  - 빌드하는 PC에도 두 글꼴이 있어야 한다. 없으면 측정이 멈춘다. Noto Sans KR은 notofonts/noto-cjk의 `SubsetOTF/KR`, 나눔명조 ExtraBold는 google/fonts의 `ofl/nanummyeongjo`에서 받는다.
  - 한글이 든 글은 라틴 전용 글꼴(`Noto Sans` 등)로 두지 않는다. 그러면 PowerPoint·PDF에서 한글이 굴림으로 바뀐다.
  - Google Slides에서 열면 고정 줄 간격(pt)이 배수로 바뀌어 줄 간격이 약 1.5배로 늘어난다. 단 끝이 넘치면 거기서 줄 간격을 다시 맞춘다.
  - 홍보 포스터(`Promo`)는 섹션 제목도 고딕이다(`heading_font=None`).
- **줄 간격:** 고정(글자 크기 × 1.3)이다. 그래서 PowerPoint와 LibreOffice가 같은 자리에 줄을 놓는다.
- **PDF 자간:** LibreOffice는 한글 옆 영문·숫자·문장부호를 1/4 em 더 띄우지만(Asian/Latin autospacing) PowerPoint는 그러지 않는다. 그래서 `render_pdf`는 LibreOffice 안에서 작은 Python 매크로로 모든 문단(표 칸 포함)의 이 설정을 끈 뒤 PDF로 내보낸다.
- **측정 검증:** 그 렌더 기준으로 포스터 문장 60개를 맞춰 보았다. 줄 수를 적게 센 경우는 없고, 55개는 같고, 5개는 한 줄 많게 셌다(LibreOffice가 한글과 괄호 사이에서도 줄을 바꾸는 경우).

## 홍보 포스터

학술대회·워크숍·세미나·논문 모집을 알리는 A3 세로 포스터다(`promo.py`의 `Promo`). 연구 포스터와 같은 엔진(글 측정, LibreOffice 렌더, 넘침·dpi 검사)과 부품(`Section`, `Text`, `Table`, `Figure`, `Split`)을 쓴다. ISO 판형은 비율이 같아 A2·A1로 확대 인쇄해도 배치가 그대로다.

- **기준:**
  - [EMBO Workshop 포스터](https://meetings.embo.org/event/27-forces-scales): 위 절반은 과학 그림, 그 위에 제목과 "날짜 | 장소"를 둔다. 아래는 작은 제목과 격자 단에 이름을 놓고, 옆 단에 마감일·QR·문의를 둔다.
  - [ETH Zürich 포스터·전단 템플릿](https://ethz.ch/staffnet/en/service/communication/corporate-design/templates.html): 그림 위에 로고 줄을 두고, 그림 아래 가장자리에 걸친 단색 "이름표" 상자에 제목을 쓴다.
  - [UW 행사 안내판 템플릿](https://www.washington.edu/brand/templates/event-materials-signage/)
- **배치:**
  - 머리 줄(로고 또는 단체 이름, 오른쪽에 행사 이름)
  - 그림(쪽 높이의 42%, 여백 안쪽): 사무용 A3 프린터의 인쇄 불가 여백을 피한다.
  - 이름표(강조색): 왼쪽 끝은 여백 밖으로 8 mm 나간다. 그래서 이름표 안 글이 본문 왼쪽 선에 맞는다.
  - 본문 3칸과 옆 단 1칸의 4단 격자
  - 바닥 선과 주최·주관 줄
  - 본문과 옆 단은 같은 줄에서 끝난다.
- **쓰는 법:**
  - `P = Promo(accent=)`
  - `P.header(단체, 영문, 행사, logo=)`
  - `P.hero(그림, "제목\n둘째 줄", "날짜 | 장소")`
  - `P.main = [...]`와 `P.side = [...]`
  - `P.footer("**주최** …")`
  - `P.save(경로)`
- **홍보용 부품:**
  - `Grid(["이름\n설명", …], cols=3)`: 발표 분야·연사·세션을 격자에 놓는다.
  - `Fact(라벨, 값, color=)`: 마감일처럼 큰 값을 보여 준다.
  - `Split(..., spans=[2, 1])`: 격자 칸 수를 비율로 나눈다.
  - QR은 `Figure(None, aspect=1, label="QR 코드", align="l")` 자리로 두고, 사용자가 만든 QR 그림을 넣는다(QR 생성 패키지는 설치하지 않았다).
- **예시:** `promo-template.pptx`는 가상의 "한국연성물질학회" 춘계 학술대회다. 학회·일정·등록비·연락처는 모두 지어낸 것이고, 주소는 예시용 도메인 `example.org`다. 표지 그림은 `pattern()`이 계산한 Gray–Scott 반응-확산 모의 결과라서 저작권 문제가 없다. 실제 행사에 쓸 때는 글과 그림을 모두 바꾼다.
- **다시 만들기:** `uv run python skills/ppt-poster/promo.py`를 실행한다(`--keep-pdf`를 주면 PDF도 남긴다). `promo-cover.jpg`를 지우면 그림을 다시 계산한다(약 15초).
