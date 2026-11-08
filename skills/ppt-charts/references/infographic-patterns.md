# 인포그래픽 패턴

배치 참고 갤러리([gallery](../gallery/README.md), PresentationGO 73종)에서 고른, 발표 차트가 "완성돼 보이는" 패턴이다. 구조만 가져오고 색·모서리·장식은 그 발표의 `templates/<id>/DESIGN.md`를 따른다.

## 공통 원칙

참고 자료 대부분이 지키는 것이고 우리 레시피도 지킨다.

1. **세 단계 위계.** 항목마다 표지(번호·기호·짧은 값) → 제목(굵게, 강조색 또는 band) → 설명(보통 굵기, 작게, ink 또는 neutral)으로 나눈다. 셋을 같은 크기·같은 색으로 쓰면 평평해 보인다.
2. **도형은 짧게, 글은 옆에.** 원·띠·막대 안에는 번호나 두세 글자만 넣고 설명은 도형 바깥에 정렬해 둔다. 긴 문장을 도형 안에 넣지 않는다.
3. **연결은 가는 선.** 항목과 중심·축을 잇는 선은 neutral 1~1.5pt로 그린다. 화살표는 순서가 있을 때만 쓴다.
4. **같은 칸, 같은 간격.** 항목 칸의 폭·높이·간격을 모두 같게 하고 글자는 칸 안에서 같은 기준선에 둔다. 들쭉날쭉한 칸은 가장 먼저 눈에 띈다.
5. **결론 하나만 강조.** 참고 자료는 항목마다 다른 색을 쓰지만 우리는 강조색을 하나만 쓴다. 나머지는 tint와 neutral로 칠한다. 순서를 보여야 하면 `steps`처럼 한 계열 색의 짙기를 바꾼다.
6. **좌우 대칭은 바깥 정렬.** 중심 도형의 양쪽에 칸을 둘 때는 왼쪽 칸 글자를 오른쪽 정렬, 오른쪽 칸 글자를 왼쪽 정렬해 중심을 향하게 한다.
7. **수치 차트에는 해석을 함께 둔다.** 퍼널 옆에 전환율, 게이지 아래에 기준값, 대시보드 위에 요약 칸을 둔다. 숫자만 늘어놓지 않는다.

가져오지 않는 것: 아이콘 남발, 무지개 색, 그림자·네오모픽·3D·아이소메트릭, 퍼즐·기어·꽃잎 같은 은유 도형, 게이지·온도계(값 하나를 장식으로 부풀린다). 은유가 내용과 정확히 맞을 때만 예외로 하고, 그 이유를 노트에 적는다.

## 관계별 대응

| 전하려는 관계 | 먼저 볼 참고 PNG (`gallery/presentationgo/` 아래, 같은 폴더에 더 있음) | 우리 도구 | 가져올 점 |
| --- | --- | --- | --- |
| 순서·절차 3~6단 | `processes/6-step-wavy-milestone-process`, `stages/three-step-split-card-process` | `steps`, `flow`, `timeline` | 축 위 번호 원 + 아래 제목·설명 칸, 위아래 번갈아 배치로 폭 확보 |
| 일정·로드맵 | `roadmap/project-milestone-roadmap-powerpoint-google-slides`, `gantt/7-week-gantt-chart` | `timeline`, 막대가 필요하면 `_box` 조합 | 시점은 굵게, 이정표 하나만 강조 |
| 전·후, 기존·제안, A vs B | `comparison/before-after-comparison-cards-powerpoint`, `comparison/split-screen-comparison-cards-powerpoint` | `compare` | 두 칸 같은 크기, 앞 칸 회색·뒤 칸 강조, 가운데 → 또는 VS, 항목 앞 −/+ 표지 |
| 한 개념의 구성 요소 4·6개 | `radial-diagrams/six-option-insight-hub-powerpoint`, `matrix-charts/four-part-central-matrix-powerpoint` | `hub` | 중심 원 + 양쪽 칸, 가는 연결선, 바깥 정렬 |
| 두 기준 분류 | `matrix-charts/quadrant-swot-diagram-powerpoint` | `matrix2x2` | 사분면 이름은 굵게, 결론 사분면 하나만 진하게 |
| 단계별 감소 | `funnel/4-step-purchase-funnel-powerpoint-google-slides` | `funnel(..., rates=True)` | 단 사이 전환율, 값은 막대 바깥 |
| 핵심 수치 2~4개 | `dashboard/project-status-dashboard-powerpoint`, `data-driven-charts-graphs/split-metrics-comparison-powerpoint-google-slides` | `kpi` | 큰 값 + 이름 + 비교 기준, 왼쪽 막대, 메시지 숫자 하나만 강조색 |
| 나란한 요약·선택지 | `text-tables/three-stage-tabbed-cards-powerpoint`, `text-tables/4-block-rounded-frames-powerpoint-diagram` | `cards` | 제목 띠 + 설명 칸, 칸 크기 통일 |
| 비율(합 100%) | 없음(아카이브의 비율 차트는 배터리·불꽃·퍼즐 은유) | `donut` | 범례 대신 직접 라벨 |
| 계층·조직 | `organizational-charts/org-chart-with-3-departments`, `trees/vertical-hierarchy-list-powerpoint-google-slides` | `diagrams.py`(flowchart TB) | 깊이 3단 이하, 같은 층은 같은 크기 |
| 겹침·교집합 | `venn-diagrams/3-circle-venn-diagram-powerpoint-google-slides` | 레시피 없음. `_canvas`에 원 2~3개(채움 투명도 0.3) | 교집합 라벨이 메시지일 때만 |
| 분기·피드백 | `flow-charts/horizontal-relationships-powerpoint-google-slides` | `diagrams.py` | 판단 노드 하나, 되돌림 화살표는 다른 색 |

## 참고 PNG를 볼 때

순서는 [ppt-charts 작업 순서](../SKILL.md#작업-순서)를 따른다. 여기서는 그 안에서 놓치기 쉬운 점만 적는다.

- 표의 경로에 `.png`를 붙여 연다. 맞지 않으면 같은 폴더의 다른 PNG를 본다.
- 참고 PNG는 대부분 Lorem Ipsum이라 실제 한국어 라벨보다 짧다. 한국어 라벨을 넣어도 칸에 들어가는지 먼저 따진다.
- 레시피가 없으면 `_box`·`_arrow`·`_canvas`로 조합하고 위 공통 원칙을 지킨다. 두 번 이상 필요하면 `charts.py`에 레시피로 추가하고 `demo`에 합성 예시를 넣는다.
- 나란히 비교했을 때 참고보다 평평하면 위계(표지·제목·설명)를 다시 나누고, 붐비면 라벨을 줄이거나 항목을 나눈다.
