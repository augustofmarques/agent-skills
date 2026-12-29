---
name: kdenlive-em-camadas
description: Makes a video as a Kdenlive project in loose, editable layers (a named track each for background, footage, highlights, text, voice, music and effects), with titles whose words can still be changed, plus a finished MP4 when wanted. Use it whenever the user asks for a video, vídeo, montagem, narrated explainer, slideshow, captions or titles over footage, a YouTube-style piece, or wants to edit by hand a video that Claude made ("quero mexer depois", "em camadas", "material solto", "abre no Kdenlive", "projeto do Kdenlive"), even when Kdenlive is not named. Not for only cutting, converting or compressing one file, which ffmpeg does alone.
---

# A video in layers, for Kdenlive

The point is that whoever asked can go on alone: every sentence, scene, voice and song is a piece of its own on a named track. A finished MP4 comes from the same project, so the two never disagree.

`scripts/kdenlive.py` writes the project file. Its first lines have an example and each method says what it takes; read it before using it. Do not write the XML by hand: Kdenlive drops what it does not understand without a word, and this file was compared with what Kdenlive saves.

## How to go about it

1. **Settle the content first.** Write the script as data: for each part, what is seen, what is written, what is said, for how long. Ask only what changes the whole piece and cannot be guessed (language, about how long, voice or not); otherwise choose, and say what was chosen. If the video states facts, check each one against its source, and in the video call a guess a guess.
2. **Make the folder.** One folder with everything, and only relative paths in the project, so that it can be moved or zipped:
   ```
   nome-do-video/
     nome-do-video.kdenlive   LEIA-ME.txt
     fonte/  vozes/  musica/  cenas/  destaques/
   programa-do-video/       # beside it: the script and the programs that made everything
   ```
   Copy into it what the user gave; never move or change their originals.
3. **Write one program that makes the project** from the script, with `Project`, `text`, `rect`, `media`, `put`, `guide` and `write`. When the user asks for a change, change the script and run it again. Once they have edited the project themselves, do not write over it: give the new one another name.
4. **Look at it** (below), correct, and only then deliver.

## The programs it needs

`kdenlive.py` uses the system's `ffmpeg`, `ffprobe` and `melt` and, where they are missing, those inside the Flatpak of Kdenlive (`org.kde.kdenlive`): do not install anything before trying. For commands of your own use `python3 scripts/kdenlive.py run ffmpeg …` (or `ffprobe`, `melt`), which finds them in the same way. Pillow is only for `film`, for measuring words by the font's `file`, and for the sheet of photographs.

Letters weigh 400 (normal) to 700 (bold). Kdenlive 23.08 and older, such as that of Ubuntu 24.04, count on another scale: for them, and for photographs made with them, `Project(..., qt5=True)`. Write the project for the version of whoever will open it; `check` says when it does not match the Kdenlive of this computer.

## What makes it good to edit

- Text that may change is a title, never painted into a picture. One title for each thing that comes and goes on its own; the same words must not be repeated in two titles that have to agree.
- Drawings that move by themselves (a wave, a circle that follows something) go in a transparent clip on a track of their own: `film(path, frames, size, fps)` makes it from Pillow pictures. Draw at twice the size and reduce, for smooth edges, unless it is pixel art. What stands still is a PNG, and what only slides, grows or fades is a PNG or a title with points in `box` and `opacity`, which can still be changed.
- Footage goes in longer than it is used, clean, so that a part can be stretched. `put(..., start=N)` chooses where it begins.
- Appearing and disappearing is `fade_in` and `fade_out`: they are Kdenlive's own and follow the end of the clip when it is stretched. Points of `opacity` do not, and what is stretched past the last one stays as it was there.
- Two clips of one track cannot overlap. To melt one background into another, use two tracks and let the upper one fade over the lower. To end in black, fade in a black title on top of everything; fading each layer out shows them through one another.
- Each sentence of the voice is a file of its own. Music goes in whole, at its own level; the volume is an effect of the clip.
- A guide at the start of each part, with its name.
- Track and bin names, clip names and LEIA-ME in the user's language. `assets/LEIA-ME.txt` is a model, in Portuguese: fill it in and take out what does not apply.

## Rules of thumb

- Someone needs about one second for 15 letters. A part lasts the longer of that and its voice plus 0.75 s.
- 1920×1080. 60 frames a second for games, 30 for the rest. Pixel art is enlarged with `flags=neighbor` by a whole number.
- Text at least 32 px high, 48 for what must be read; keep 40 px from the edges.
- A font that the user may not have goes in `fonte/`, if its licence lets it. Without it Kdenlive uses another and the lines fall out of place. For centred or right-aligned words give `text` the font's `file`, and it measures them.
- Sound: 48 kHz, the voice about 12 dB over the music, the whole near −16 LUFS with the peak under −1 dB (`python3 scripts/kdenlive.py run ffmpeg -hide_banner -nostats -i x -af ebur128=peak=true:framelog=quiet -f null -`). To lower the music while someone speaks, give `level` as a list of points.
- Music, images and brands of others: use them if the user asks, and say once that YouTube may claim or block the video.

## Music

The user's file comes first. Asked to make one, a short program with numpy is enough for a quiet background: a slow chord progression, plucked notes with a fast attack and a long decay, a soft bass, a little echo; end it on the first chord instead of cutting it. Nobody has heard it until the user does, so say so.

## Voice

Use the voice tool that the session has. If there is none and the user wants a voice, Kokoro (`kokoro-onnx`, runs on a CPU, has Portuguese and English) reads clearly but flatly; Chatterbox imitates a reference recording and acts, slowly (about a minute a sentence on a CPU). Listen through a transcriber such as whisper before believing a take: they skip the end of sentences and stumble on names and numbers, which are better written out ("três e cinco"). Never imitate the voice of a real person without their permission. Offer the project with the voice track ready to be turned off or replaced.

## Look before delivering

```sh
python3 scripts/kdenlive.py check FOLDER/NAME.kdenlive --frames 90 600 1500 --out FOTOS --window
```

It lists missing files, absolute paths and fonts; photographs those frames through `melt`, the engine of Kdenlive, and puts them all in one sheet; and with `--window` opens a copy in Kdenlive itself, on a hidden screen, and photographs the window (Debian/Ubuntu: `apt-get install melt kdenlive xvfb xdotool imagemagick`). With only the Flatpak there is no photograph of the window: Kdenlive opens the project without a screen and says whether it finds an error, but it accepts even an empty timeline, so look harder at the frames, and say that the window was not seen. Keep FOTOS outside the folder that is delivered. Look at one frame of every kind of part, and at one in the middle of each fade. In the window, look for every track and clip: what Kdenlive did not understand is simply not there. A photograph that says INVALID had no display.

Without `melt` anywhere, say that the project was checked only on paper. On the user's own computer, never open Kdenlive on their desktop unless they ask.

For the MP4: `python3 scripts/kdenlive.py mp4 FOLDER/NAME.kdenlive`, which puts NAME.mp4 beside the folder, some two to five times the length of the video. If it takes more than a couple of minutes, run it in the background. Then check the length, the loudness and a few frames of the file itself.

## Delivering

`python3 scripts/kdenlive.py zip FOLDER` makes the zip; send it with the MP4. Google Drive's connector takes only about 7 MB a file, which is less than nearly any video: send those in the conversation. In the message: what the video has and its length, what is loose and what is not (for instance a drawing that is already video), what to do first (the font), what was only checked by a machine, such as a voice nobody has heard. Tell only the version of Kdenlive in which it was really opened.
