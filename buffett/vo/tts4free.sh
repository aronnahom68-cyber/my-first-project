#!/bin/sh
# TTSforfree clips (no tag): slow 3% to match the FreeTTS clips, trim trailing silence, join parts with 0.35 s pauses.
conv(){ ffmpeg -y -loglevel error -i $1.mp3 -af "atempo=0.97,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse" -ar 48000 -ac 1 $1.part.wav; }
for b in "$@"; do
  parts=$(ls $b.mp3 ${b}[a-z].mp3 2>/dev/null | sed 's/.mp3//')
  list=""; for p in $parts; do conv $p; list="$list $p.part.wav"; done
  python3 - $b $list <<'PY'
import sys, numpy as np
from scipy.io import wavfile
out, files = sys.argv[1], sys.argv[2:]
gap = np.zeros(int(0.35*48000), np.float32); xs=[]
for i,f in enumerate(files):
    _,x=wavfile.read(f); x=x.astype(np.float32)/32768; xs += ([gap] if i else []) + [x]
y=np.concatenate(xs); n=int(0.06*48000); y[-n:]*=np.linspace(1,0,n); wavfile.write(out+".wav",48000,(np.clip(y,-1,1)*32767).astype(np.int16))
print(out, round(len(y)/48000,2))
PY
  rm -f $b*.part.wav
done
