---
name: video-de-codigo
description: Makes narrated videos about source code, in one reusable style (a code editor window over an animated background, a typed opening, the real line of code lit up, its translation or explanation, footage beside it, dates, end cards), in one or two languages, from a script written as data to a layered Kdenlive project and an MP4. Use it when the user wants a video, a series or a channel about code, code comments, bugs, git history, how a program or a game works, a "vídeo sobre código", or wants a second video in the style of one made with this skill. Not for cutting or converting a file, and not for videos that show no code (use kdenlive-em-camadas).
---

# A video about code, in a style that can be repeated

A new video is a new **script**, not a new program. The programs in `scripts/` draw, speak, assemble and check.
The programs and their messages are in Portuguese; answer the user in their own language.

Needs Python 3 with PySide6, and ffmpeg and melt (the system's, or those inside the Flatpak of Kdenlive). The voice is optional.

## First time

Copy `scripts/` into the user's project (for instance `tools/video/`), so that their scripts live with their work and survive updates of this skill.
Then set the look once, for the whole series, and have the user approve it from pictures:

- `letras.py` is the theme: letters, colours, background. Replace it, keeping the names, for another look. `fonte.py` says which font the Kdenlive titles use.
- `VIDEO_FONTE=font.ttf`: a monospaced font; it has to cover every script that the code has (Unifont does for Japanese).
- `VIDEO_LETRAS=cp932`: the encoding of the code files, when it is not UTF-8.

## The order

| Step | Command (`V` is `python3 -B video.py`) | Who approves |
| --- | --- | --- |
| 1. List of scenes, each with its file, line and source of every fact | a short table in the conversation | **the user** |
| 2. Script | `V novo NAME`, then replace what is marked TROQUE | |
| 3. A picture of every part | `V fotos NAME [pt] SHEET.png` | look at it yourself |
| 4. Voices | `V vozes NAME [pt] FOLDER` | **the user listens first** |
| 5. Kdenlive project | `V projeto NAME [pt] FOLDER PROJECT` | |
| 6. Check | `V confere PROJECT.kdenlive PICTURES` | look at the pictures |
| 7. MP4, from the project itself | `V filme PROJECT.kdenlive OUT.mp4` | **the user watches** |

Lengths come out of the recorded voices, so after a line changes run 4 and 5 again; step 4 records only what changed. In step 5, `--so-xml` redoes
titles, sound and timing without drawing the backgrounds again: use it only if no part changed its length or its drawing. `--desde N` draws again from part N on.
Each text is written once in both languages, `L(english, portuguese)`; finish one language before starting the other.

`vozes` runs Kokoro in a container on another computer over ssh (`DECK_HOST`; see the start of `vozes.py`), so that the user's own stays free.
Without one, make `ID.wav` files with any voice tool and put them in the folder: only the names matter. Without voices, the lengths are estimated from the text.

## The parts

`abertura` (typed title), `intro` (photographs and a drawing of text becoming numbers), `aula` (a frozen piece of code with steps beside it), `cena` (one line of code, what it says, the
context, the footage), `historico` (dates), `contagem` (end card with numbers), `creditos`. The start of `molde.py` says what each takes. A scene with `clip=''` has no footage.
The counter at the top (sanity, patience, bugs left) is the thread of the video: choose one, and the colours follow it from blue to red.

## What was learned by making one

- **Say early what the viewer is looking at.** Somebody who does not program needs one minute on what source code and a comment are.
- **Real pictures** in the introduction, with a free licence, the author and licence written down, and the credit in the credits when it is asked for.
- **Nothing covers the action.** Counters and diagrams stay outside the footage; if a scene needs it, make the footage larger.
- **Speech:** whole sentences in normal spelling. "booooard" comes out garbled: stretch with `estica`, up to 1.35. Many short pieces sound halting.
- **Shouting and doubt** come from the direction (`tom`, `var`, `fim`), and a repeated joke grows each time.
- **The code is shown as it was written**, mistakes included; a translation says that it is one, and a guess is called a guess.
- Typing sounds are real key hits (`teclas.flac`, CC0), and the typed opening has no voice.
- One second for every 15 letters to read.
- Compare recorded music with an independent recording from its first second.
- You cannot hear: say what was measured (loudness, length) and that nobody has listened yet.

## Limits

Never write over a project that the user already has: give the new one another name. Never open Kdenlive on their screen. Ask before downloading anything.
Do not imitate a real person's voice without permission. Say once that YouTube may claim music, images or footage of others. For everything else about the project
file, follow `kdenlive-em-camadas`, in this same marketplace.
