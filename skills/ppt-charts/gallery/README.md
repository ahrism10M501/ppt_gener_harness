# 차트 배치 참고 갤러리

`ppt-charts`가 차트 **배치**를 고를 때 여는 참고 슬라이드다. 빌드에는 쓰이지 않는다. 어떤 관계에 어떤 파일을 여는지, 무엇을 가져오고 무엇을 버리는지는 [인포그래픽 패턴](../references/infographic-patterns.md)이 정한다.

## PresentationGO

[PresentationGO](https://www.presentationgo.com/)의 무료 단일 차트 슬라이드 73개다. 목록은 [presentationgo.txt](presentationgo.txt)(`분류 slug`)에 있다.

```text
presentationgo/<분류>/<slug>.pptx   # 원본(밝은 배경, 어두운 배경, 크레딧 슬라이드)
presentationgo/<분류>/<slug>.png    # 첫 장 미리보기(이것을 연다)
```

- **라이선스:** 출처를 밝히면 발표에 쓸 수 있다. 재배포·재판매·서브라이선스와 템플릿 공유 플랫폼 업로드는 금지다. 그래서 `presentationgo/`는 git에서 제외하고 목록과 스크립트만 추적한다.
- **받기:** `bash skills/ppt-charts/gallery/fetch.sh`. 네트워크로 73개를 받으므로 사용자 확인 뒤에 실행한다. 이미 있는 파일은 건너뛰고, LibreOffice와 `pdftoppm`이 있으면 PNG 미리보기를 만든다.
- **원본 페이지:** `https://www.presentationgo.com/presentation/<slug>/`
- **출처 표기:** 원본 PPTX 슬라이드를 덱에 그대로 넣을 때만 캡션이나 참고 슬라이드에 PresentationGO를 적는다. 배치만 참고해 다시 그린 그림은 표기하지 않는다.

Slidesgo·SlideModel·SlideEgg는 로그인과 다운로드 횟수 제한이 있고 Power-user는 PowerPoint 플러그인이라 받지 않았다. 직접 받으면 `gallery/<사이트>/`에 두고 같은 규칙(git 제외, 출처 표기)을 따른다.
