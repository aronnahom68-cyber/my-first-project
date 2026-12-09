"""Cut the guest-tier spoken 'FreeTTS' tag from the end of each FreeTTS clip: find the last pause (>=0.5 s)
that is followed by less than 3 s of sound, cut there, fade 60 ms, write 48 kHz mono wav."""
import glob, re, subprocess, sys
for mp in sorted(glob.glob("*.mp3")):
    b = mp[:-4]
    tot = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",mp],capture_output=True,text=True).stdout)
    log = subprocess.run(["ffmpeg","-i",mp,"-af","silencedetect=noise=-40dB:d=0.5","-f","null","-"],capture_output=True,text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
    cut = tot
    # pause followed by a short burst (the tag) and then the end
    for s, e in zip(st, en):
        nxt = [x for x in st if x > e]
        tail_end = nxt[0] if nxt else tot
        if e < tot - 0.3 and tail_end - e < 3.0 and (not nxt or nxt[0] >= tot - 1.2):
            cut = s + 0.08
            break
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",mp,"-t","%.3f"%cut,"-af","afade=t=out:st=%.3f:d=0.06"%max(0,cut-0.06),"-ar","48000","-ac","1",b+".wav"],check=True)
    print("%-4s cut %.2f of %.2f (tag %.2f s)" % (b, cut, tot, tot-cut))
