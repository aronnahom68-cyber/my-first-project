#!/bin/sh
# Cold-open line "Take away the money, and what's left?" cut from the start of s19.wav (run after tts4free.sh s19)
ffmpeg -y -loglevel error -i s19.wav -ss 0.20 -t 1.95 -af "afade=t=in:d=0.03,afade=t=out:st=1.85:d=0.1" cold.wav
