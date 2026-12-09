#!/bin/sh
# Remove the trailing spoken "FreeTTS" tag (guest tier) from each clip: cut at the last pause before it.
for f in s*.mp3; do
  b=${f%.mp3}
  [ -f $b.wav ] && continue
  ss=$(ffmpeg -i $f -af silencedetect=noise=-40dB:d=0.3 -f null - 2>&1 | grep -o 'silence_start: [0-9.]*' | tail -2 | head -1 | cut -d' ' -f2)
  tot=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
  # only trim if the tail after the pause is a short tag (< 4 s)
  if python3 -c "import sys;sys.exit(0 if $tot-$ss<4.0 else 1)"; then end=$(python3 -c "print($ss+0.08)"); else end=$tot; fi
  ffmpeg -y -loglevel error -i $f -t $end -af "afade=t=out:st=$(python3 -c "print(max(0,$end-0.06))"):d=0.06" -ar 48000 -ac 1 $b.wav
  echo "$b $end of $tot"
done
