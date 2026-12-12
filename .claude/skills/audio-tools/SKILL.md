---
name: audio-tools
description: Set up and use two Python audio tools for video work - librosa (find the beats, tempo and hits in music, to cut or animate on the beat) and whisperX (speech to text with a time for every word, for captions, subtitles and finding where something is said). Use whenever a video job needs beat times, music tempo, word-level timestamps, an .srt or .vtt file, or a transcript of a talking video.
license: librosa is ISC, whisperX is BSD-2-Clause. Both are installed from PyPI, not copied here.
---

# Audio tools: librosa and whisperX

These are Python libraries, not skills of their own. Install them the first time a job needs them;
they are not vendored in this repository.

- librosa: https://github.com/librosa/librosa
- whisperX: https://github.com/m-bain/whisperX

## librosa: beats and tempo

```bash
pip install librosa soundfile
```

```python
import librosa, numpy as np

y, sr = librosa.load("music.mp3")                       # mono, 22050 Hz
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")   # beats are seconds
onsets = librosa.onset.onset_detect(y=y, sr=sr, units="time")      # every hit, seconds
bpm = float(np.atleast_1d(tempo)[0])                     # librosa 1.0 returns an array
print(bpm, [round(float(t), 3) for t in beats])
```

Turn seconds into frames for the video with `round(t * fps)`. Use beats for cuts and onsets for
smaller accents (pops, text hits). `librosa.load` reads mp3 and m4a only if ffmpeg is installed;
otherwise convert first: `ffmpeg -i in.m4a -ac 1 music.wav`.

## whisperX: words with times

```bash
pip install whisperx
```

On a computer without an NVIDIA GPU (and on Mac) run on the CPU:

```bash
whisperx talk.wav --compute_type int8 --device cpu --output_format srt
```

- `--model small` is the default; `--model large-v2` is more accurate and slower.
- `--language en` skips language detection; pass the right code for other languages.
- `--highlight_words True` marks each word's timing in the .srt.
- `--diarize` labels who is speaking; it needs a Hugging Face token (see the whisperX README).
  Ask the user for it; never write a token into this repository.

From Python, for word times (to animate captions word by word):

```python
import whisperx

device, compute_type = "cpu", "int8"
audio = whisperx.load_audio("talk.wav")
model = whisperx.load_model("small", device, compute_type=compute_type)
result = model.transcribe(audio, batch_size=8)
align, meta = whisperx.load_align_model(language_code=result["language"], device=device)
result = whisperx.align(result["segments"], align, meta, audio, device)
for seg in result["segments"]:
    for w in seg.get("words", []):
        print(w.get("start"), w.get("end"), w["word"])   # start/end can be missing for numbers
```

The first run downloads the speech models (hundreds of MB). Extract the audio from a video with
`ffmpeg -i video.mp4 -ac 1 -ar 16000 talk.wav`.

## Which skills use this

- captions, caption-animation, kinetic-typography, talking-head, shorts, reel-recut: whisperX word times.
- beat-sync-editing, photo-slideshow, sound-effects, cinetic, motionmaxxing: librosa beats and onsets.
