# Episode 02 — final film (split for GitHub)

GitHub refuses files over 100 MB, so the 1080p film (6 Mbps, 16:14, 727 MB)
is stored here as 9 pieces. Join them back into one MP4:

**Mac / Linux** (Terminal, in this folder):

    cat E02.mp4.part* > WhatHappensWhenACountryGoesBroke_MoneyMind_E02.mp4

**Windows** (Command Prompt, in this folder):

    copy /b E02.mp4.part00+E02.mp4.part01+E02.mp4.part02+E02.mp4.part03+E02.mp4.part04+E02.mp4.part05+E02.mp4.part06+E02.mp4.part07+E02.mp4.part08 WhatHappensWhenACountryGoesBroke_MoneyMind_E02.mp4

The SHA-256 of the joined file is in `E02.mp4.sha256`.
