#!/bin/bash
# Render silent drafts of every episode into episodes/<name>/out/<name>-DRAFT.mp4
cd "$(dirname "$0")/episodes"
for ep in 02-short-p99-lying 03-short-find-the-knee 01-whambam-explainer; do
  (cd $ep && npx --yes hyperframes@0.8.185 render --output out/$ep-DRAFT.mp4) || echo "FAILED $ep"
done
