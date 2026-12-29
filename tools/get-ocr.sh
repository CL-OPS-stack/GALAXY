#!/usr/bin/env bash
# Puts the text recognition engine (Tesseract, Apache-2.0) into the app folder given as $1.
# Also puts the app's typefaces there, so nothing has to come from the internet.
# The English reading data is already in vendor/ocr. Versions are pinned to match index.html.
set -euo pipefail
out="$1/vendor/ocr"; tmp="$(mktemp -d)"; mkdir -p "$out"
(cd "$tmp" && npm init -y > /dev/null && npm install --no-audit --no-fund tesseract.js@5.1.1 > /dev/null)
cp "$tmp/node_modules/tesseract.js/dist/tesseract.min.js" "$tmp/node_modules/tesseract.js/dist/worker.min.js" "$out/"
cp "$tmp/node_modules/tesseract.js-core/tesseract-core-simd-lstm.wasm.js" "$tmp/node_modules/tesseract.js-core/tesseract-core-lstm.wasm.js" "$out/"
cp "$tmp/node_modules/tesseract.js/LICENSE.md" "$out/LICENSE.md"
# Typefaces (SIL Open Font License)
fonts="$1/vendor/fonts"; mkdir -p "$fonts/files"; : > "$fonts/fonts.css"
(cd "$tmp" && npm install --no-audit --no-fund @fontsource/inter@5 @fontsource/space-grotesk@5 @fontsource/eb-garamond@5 > /dev/null)
for f in inter/400 inter/500 inter/600 inter/700 space-grotesk/500 space-grotesk/700 eb-garamond/400 eb-garamond/500 eb-garamond/400-italic; do
  p="$tmp/node_modules/@fontsource/${f%%/*}"
  sed -E 's/, *url\([^)]*\.woff\) *format\(.woff.\)//' "$p/${f##*/}.css" >> "$fonts/fonts.css"
  cp "$p/LICENSE" "$fonts/${f%%/*}-LICENSE"
done
for f in $(grep -oE '[a-z0-9-]+\.woff2' "$fonts/fonts.css" | sort -u); do cp "$tmp"/node_modules/@fontsource/*/files/"$f" "$fonts/files/"; done
du -sh "$fonts"; ls -la "$out"; rm -rf "$tmp"
