#!/usr/bin/env bash
# PresentationGO 참고 차트를 presentationgo/<분류>/<slug>.pptx와 미리보기 PNG로 받는다(git 제외, 재배포 금지).
# 사용: bash skills/ppt-charts/gallery/fetch.sh   (LibreOffice·pdftoppm이 있으면 PNG도 만든다)
set -eu
cd "$(dirname "$0")"
UA='Mozilla/5.0'
while read -r cat slug; do
  out="presentationgo/$cat/$slug.pptx"
  mkdir -p "presentationgo/$cat"
  [ -f "$out" ] && continue
  url=$(curl -sL -A "$UA" "https://www.presentationgo.com/presentation/$slug/" \
    | grep -oE 'href="https://www.presentationgo.com/download/[^"]+"' | grep -v google | head -1 \
    | sed 's/href="//;s/"$//;s/&amp;/\&/g')
  [ -n "$url" ] || { echo "download link not found: $slug" >&2; continue; }
  curl -sL -A "$UA" -o "$out" "$url"
  sleep 1
done < presentationgo.txt
command -v libreoffice >/dev/null && command -v pdftoppm >/dev/null || exit 0
tmp=$(mktemp -d)
for f in presentationgo/*/*.pptx; do
  png="${f%.pptx}.png"; [ -f "$png" ] && continue
  libreoffice --headless --convert-to pdf --outdir "$tmp" "$f" >/dev/null 2>&1 || continue
  pdftoppm -png -r 40 -f 1 -l 1 -singlefile "$tmp/$(basename "${f%.pptx}").pdf" "${f%.pptx}"
done
