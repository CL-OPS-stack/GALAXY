#!/usr/bin/env bash
# Puts the text recognition engine (Tesseract, Apache-2.0) into the app folder given as $1.
# The English reading data is already in vendor/ocr. Versions are pinned to match index.html.
set -euo pipefail
out="$1/vendor/ocr"; tmp="$(mktemp -d)"; mkdir -p "$out"
(cd "$tmp" && npm init -y > /dev/null && npm install --no-audit --no-fund tesseract.js@5.1.1 > /dev/null)
cp "$tmp/node_modules/tesseract.js/dist/tesseract.min.js" "$tmp/node_modules/tesseract.js/dist/worker.min.js" "$out/"
cp "$tmp/node_modules/tesseract.js-core/tesseract-core-simd-lstm.wasm.js" "$tmp/node_modules/tesseract.js-core/tesseract-core-lstm.wasm.js" "$out/"
cp "$tmp/node_modules/tesseract.js/LICENSE.md" "$out/LICENSE.md"
ls -la "$out"; rm -rf "$tmp"
