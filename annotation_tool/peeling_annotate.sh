#!/bin/sh

# Annotation script for peeling dataset.'
# Calls annotate.py on each mp4 file.
# Use Ctrl+C in terminal window to stop script.

CLASSES="no_instrument instrument_detected gripping"
VIDEO_DIR="/Users/gourdin.b/Documents/Studium/TUM/CS/dataset/videos"

COUNTER="0"

for f in $VIDEO_DIR/*.mp4; do
  [ -f "$f" ] || break 

  COUNTER=$(($COUNTER+1))
  [ "$COUNTER" -lt 7 ] && echo "Skipping $f" && continue

  python3 annotate.py $CLASSES $f $(basename $f)_labels.csv
done
