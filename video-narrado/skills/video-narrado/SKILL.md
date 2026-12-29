---
name: video-narrado
description: Makes narrated explainer videos about games, software, source code, maps, prototypes, cut content, history or any subject told with images, footage, quotes, dates and numbers, each in the visual style of its own subject (a Half-Life 2 video looks like Half-Life 2, a Mega Drive one like the Mega Drive), in one or two languages, from a script written as data to a layered Kdenlive project and an MP4. Use it when the user wants a video essay, a documentary, a "vídeo sobre" a game or a program, a play-by-play, a before and after, a video about code or code comments, a series or channel with a reusable look, or another video like one made with this skill. Not for cutting or converting a file.
---

# A narrated video, in the style of its subject

Three things are kept apart, so that each new video costs only what is new in it:

- **The engine** (`molde.py`, `projeto.py`, `video.py`, `vozes.py`): timing, voices, music, the Kdenlive project. Never rewritten.
- **The theme** (`temas/NAME.py`): letters, colours, background, window and counter. One for each subject, reused by the videos about it.
- **The script** (`roteiros/NAME.py`): the parts and their words, as data, in both languages.

The programs and their messages are in Portuguese; answer the user in their own language.
Needs Python 3 with PySide6, and ffmpeg and melt (the system's, or those inside the Flatpak of Kdenlive). The voice is optional.

## First

1. Copy `scripts/` into the user's project (for instance `tools/video/`), so that their scripts and themes live with their work and survive updates of this skill.
2. **See what the user has** before proposing scenes: images, footage, maps, documents, code, notes with sources. The material picks the parts, by the table below.
3. **Settle the theme**, from pictures, before anything else is made.

## The theme: the look comes from the subject

Ask what a player or user of that thing sees all the time: its menu, its HUD, its letters, its background. Take the window, the counter and the colours from there.

- `temas/neutro.py` is the plain one and says at its start which names a theme has to give. `temas/pc2004.py` is a complete example of another look (a 2004 PC shooter: amber counters in
  dark boxes, a grey-green menu window, mixed case): copy it and change it. `VIDEO_TEMA=NAME`, or the line in the script, chooses it.
- A theme can change only colours (the names at the start of `molde.py`), the letters, or, with a class `Estilo`, how a piece is drawn: `moldura` (window frame), `hud` (counter), `tabs`, `caixa` (the box that marks something).
- **Real sources beat imitation**: fonts, screenshots and graphics from the user's own copy of the game, kept in their project and not published. `VIDEO_FUNDO=IMAGE` puts a screenshot, blurred, behind everything in `pc2004`.
- `Molde(..., tela=(width, height))` is the size of the footage: `(320, 224)` for a Mega Drive (enlarged by whole numbers, without smoothing), `(1280, 720)` for a PC game.
- Keep in every theme: text at least 27 px high, one strong colour used only for what is being talked about, and footage without anything over it.
- The counter at the top is the thread of the video: sanity, health, days left, version. Choose one; as it falls, `level` changes the colours. With nothing that falls, leave it at 100.

## The parts, by what the user has

| Material | Part (`kind`) |
| --- | --- |
| A map, a drawing, a screenshot, a page of a magazine | `imagem`: the camera travels over it and boxes mark what matters |
| Before and after, two versions, prototype and final | `compara`: two or three images or clips side by side |
| Gameplay to be explained, step by step | `clipe`: large footage, text beside it, and steps that freeze the picture |
| What somebody said, with the source | `citacao`: the words, who, where, why it matters, and a photograph |
| Percentages, sizes, counts | `numeros`: bars of one single measure, from zero, with the number written |
| Dates | `historico`: they come in one by one |
| A line of code or a comment | `cena`: the real line lit up, what it says, the context, the footage |
| An idea about code, for who does not program | `aula`: a frozen piece of code with steps beside it |
| How the thing is made | `intro`: photographs and a drawing of text becoming numbers (made for consoles) |
| Beginning, end of a block, end | `abertura` (typed title), `contagem` (card with numbers), `creditos` |

The start of `molde.py` says what each one takes. A kind that is missing is a method with its name in a theme's `Estilo`, if only that look uses it, or in `molde.py`, if any video could.

## The order

| Step | Command (`V` is `python3 -B video.py`) | Who approves |
| --- | --- | --- |
| 1. List of parts, each with its material and the source of every fact | a short table in the conversation | **the user** |
| 2. Theme | a picture of each kind of part it will use | **the user** |
| 3. Script | `V novo NAME [THEME]`, then replace what is marked TROQUE | |
| 4. A picture of every part | `V fotos NAME [pt] SHEET.png` | look at it yourself |
| 5. Voices | `V vozes NAME [pt] FOLDER` | **the user listens first** |
| 6. Kdenlive project | `V projeto NAME [pt] FOLDER PROJECT` | |
| 7. Check | `V confere PROJECT.kdenlive PICTURES` | look at the pictures |
| 8. MP4, from the project itself | `V filme PROJECT.kdenlive OUT.mp4` | **the user watches** |

Lengths come out of the recorded voices, so after a line changes run 5 and 6 again; step 5 records only what changed. In step 6, `--so-xml` redoes
titles, sound and timing without drawing the backgrounds again: use it only if no part changed its length or its drawing. `--desde N` draws again from part N on.
Each text is written once in both languages, `L(english, portuguese)`; finish one language before starting the other.
In the project, the texts of `cena`, `clipe`, `imagem`, `compara` and `citacao`, the footage of `cena` and `clipe`, the voices and the songs are loose pieces; the rest is in the background of each part.

`vozes` runs Kokoro in a container on another computer over ssh (`DECK_HOST`; see the start of `vozes.py`), so that the user's own stays free.
Without one, make `ID.wav` files with any voice tool, an online service or the user's own microphone, and put them in the folder: only the names matter. Without voices, the lengths are estimated from the text.

## What was learned by making one

- **Say early what the viewer is looking at.** Somebody from outside needs one minute on the basics.
- **Real pictures** in the introduction, with a free licence, the author and licence written down, and the credit in the credits when it is asked for.
- **Nothing covers the action.** Counters and diagrams stay outside the footage; only the box of a frozen step goes over it.
- **Every fact has a source**, and a guess is called a guess. Code is shown as it was written, mistakes included; a translation says that it is one.
- **Speech:** whole sentences in normal spelling. "booooard" comes out garbled: stretch with `estica`, up to 1.35. Many short pieces sound halting.
- **Shouting and doubt** come from the direction (`tom`, `var`, `fim`), and a repeated joke grows each time.
- A free voice may be good in English and poor in another language: let the user hear three before choosing, and offer that they record.
- Typing sounds are real key hits (`teclas.flac`, CC0), and the typed opening has no voice.
- One second for every 15 letters to read.
- Compare recorded music with an independent recording from its first second.
- You cannot hear: say what was measured (loudness, length) and that nobody has listened yet.

## Limits

Never write over a project that the user already has: give the new one another name. Never open Kdenlive on their screen. Ask before downloading anything.
Do not imitate a real person's voice without permission. Say once that YouTube may claim music, images or footage of others. For everything else about the project
file, follow `kdenlive-em-camadas`, in this same marketplace.
