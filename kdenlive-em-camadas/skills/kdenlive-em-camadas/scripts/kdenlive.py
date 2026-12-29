#!/usr/bin/env python3
"""Writes a Kdenlive project out of loose pieces: tracks with names, clips, titles whose words can be changed, volumes, fades and guides.

    from kdenlive import Project, text, rect
    p = Project('folder', sound=['Efeitos', 'Música', 'Voz'], image=['Fundo', 'Vídeo', 'Texto'])        # from the bottom up, as they are drawn
    music = p.media('musica/tema.flac', bin='Músicas')                                                  # files are inside the folder, by relative path
    p.put('Música', 0, 1200, music, level=-12, fade_out=60)                                             # track, first frame, how many frames
    p.put('Texto', 90, 240, p.title('Abertura', [text(960, 480, 'Olá', 96, align='center', font='DejaVu Sans')]))
    p.guide(90, 'Abertura'); p.write('meu-video')                                                       # folder/meu-video.kdenlive

    python3 kdenlive.py check FOLDER/NAME.kdenlive [--frames 100 500 --out DIR] [--window]              # is everything there? with melt, photographs of frames and a sheet of them all;
                                                                                                        # --window: opens it in Kdenlive on a hidden screen and photographs the window
    python3 kdenlive.py zip FOLDER                                                                      # FOLDER.zip, beside it

Everything is in frames, never in seconds (Project.frames turns one into the other). Python alone writes; `media` needs ffprobe, and the photographs, melt and a display (xvfb-run is used when
there is none). The format is that of Kdenlive 23.08 (document 1.1), compared with a file that it saved; later versions open it and convert it to their own.
"""
import json, os, re, shutil, subprocess, sys, tempfile, uuid, zipfile
from pathlib import Path
from xml.sax.saxutils import escape


def color(c):
    """(r, g, b), (r, g, b, a) or '#rrggbb' as the titles want it."""
    if isinstance(c, str):
        c = c.lstrip('#'); c = ''.join(x*2 for x in c) if len(c) in (3, 4) else c
        if len(c) not in (6, 8): raise ValueError(f'not a colour: {c}')
        c = tuple(int(c[i:i+2], 16) for i in range(0, len(c), 2))
    return ','.join(map(str, (*c, 255)[:4]))


def place(x, y): return f'<position x="{x:g}" y="{y:g}"><transform>1,0,0,0,1,0,0,0,1</transform></position>'


def rect(x, y, w, h, fill=None, line=None, thick=0):
    """A rectangle of a title."""
    return lambda z: f'<item type="QGraphicsRectItem" z-index="{z}">{place(x, y)}<content brushcolor="{color(fill) if fill else "0,0,0,0"}" pencolor="{color(line) if line else "0,0,0,0"}" penwidth="{thick if line else 0}" rect="0,0,{w:g},{h:g}"/></item>'


def text(x, y, words, size, fill=(255, 255, 255), font='DejaVu Sans', align='left', width=None, weight=50, outline=0, outline_color=(0, 0, 0), file=None):
    """Words of a title. x is the left edge, the middle or the right edge, by `align`; `\\n` breaks the line. The font has to be installed where the project is opened. Centred and right-aligned words
    need their real width: give `file`, the font's file, for Pillow to measure them, or `width`, that of the widest line; without either the place is only near. weight: 50 normal, 75 bold."""
    if file and not width: from PIL import ImageFont; f = ImageFont.truetype(str(file), size); width = max(f.getlength(r) for r in words.split('\n'))
    w = width or max(len(r) for r in words.split('\n'))*size*.6; left = x-w*{'left': 0, 'center': .5, 'right': 1}[align]
    return lambda z: (f'<item type="QGraphicsTextItem" z-index="{z}">{place(left, y)}<content alignment="{dict(left=1, right=2, center=4)[align]}" box-height="{size}" box-width="{w:g}" font="{escape(font)}" font-color="{color(fill)}" '
                      f'font-italic="0" font-outline="{outline:g}" font-outline-color="{color(outline_color)}" font-pixel-size="{size}" font-underline="0" font-weight="{weight}" letter-spacing="0" shadow="0;#64000000;3;3;3" tab-width="80" '
                      f'typewriter="0;2;1;0;0">{escape(words)}</content></item>')


class Project:
    def __init__(self, folder, sound=('Efeitos', 'Música', 'Voz'), image=('Fundo', 'Vídeo', 'Texto'), fps=60, size=(1920, 1080)):
        self.folder, self.sound, self.image, self.fps, self.size = Path(folder), list(sound), list(image), fps, size
        self.clips, self.bins, self.guides, self.tracks = {}, {}, [], {t: [] for t in self.sound+self.image}

    def frames(self, seconds): return round(seconds*self.fps)

    def _clip(self, key, bin, **what):
        if key not in self.clips: self.bins.setdefault(bin, len(self.bins)+3); self.clips[key] = dict(id=len(self.clips)+20, bin=self.bins[bin], **what)
        return self.clips[key]

    def media(self, path, bin='Arquivos', name=None, length=None, kind=None):
        """A file of the folder: 'video', 'audio', 'both' or 'picture'. What is not said, ffprobe tells."""
        path = str(path)
        if path in self.clips: return self.clips[path]
        if kind is None and path.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.svg')): kind = 'picture'
        if kind is None or length is None and kind != 'picture':
            d = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(self.folder/path)], capture_output=True, check=True).stdout); has = {s['codec_type'] for s in d['streams']}
            kind = kind or ('both' if has >= {'video', 'audio'} else 'video' if 'video' in has else 'audio'); length = length or int(float(d['format']['duration'])*self.fps+.01)
            streams = {s['codec_type']: s['index'] for s in reversed(d['streams'])}
        else: streams = {'video': 0, 'audio': 0}
        return self._clip(path, bin, name=name or Path(path).stem, path=path, xml=None, kind=kind, length=length or 1, streams=streams)

    def title(self, name, items, bin='Textos', background=None):
        """A title: rect() and text(), from the back to the front. Two clicks on it in Kdenlive open the words."""
        w, h = self.size; items = ([rect(0, 0, w, h, background)] if background else [])+list(items)
        xml = f'<kdenlivetitle LC_NUMERIC="C" duration="300" height="{h}" out="299" width="{w}">'+''.join(i(z) for z, i in enumerate(items))+f'<startviewport rect="0,0,{w},{h}"/><endviewport rect="0,0,{w},{h}"/><background color="0,0,0,0"/></kdenlivetitle>'
        return self._clip((name, xml), bin, name=name, path=None, xml=xml, kind='title', length=1)

    def put(self, track, at, long, clip, start=0, box=None, opacity=None, level=None, fade_in=0, fade_out=0):
        """A clip in a track, from frame `at`, for `long` frames, beginning at its own frame `start`.
        box: (x, y, w, h), where a picture goes, when it is not the whole screen, or [(frame, (x, y, w, h)), ...] for it to move; opacity: 0 to 1, or [(frame, 0 to 1), ...];
        level: decibels, or [(frame, dB), ...]. Those frames count from where the clip begins on the track.
        fade_in, fade_out: how many frames, of the sound in a sound track and of the opacity in the others. They are Kdenlive's own and follow the end of the clip when somebody stretches it;
        points of box, opacity and level stay where they are."""
        if at < 0 or start < 0: raise ValueError(f"{track}: {clip['name']} at {at}, from {start}")
        if fade_in < 0 or fade_out < 0 or fade_in+fade_out > long: raise ValueError(f"{track}: {clip['name']} lasts {long} frames, and its fades {fade_in}+{fade_out}")
        for what in (box, opacity, level):
            if isinstance(what, list) and (not what or [k for k, _ in what] != sorted({k for k, _ in what})): raise ValueError(f"{track}: {clip['name']}: points out of order")
        if track not in self.tracks: raise ValueError(f'no track {track}: {list(self.tracks)}')
        if (track in self.sound) != (clip['kind'] == 'audio') and clip['kind'] != 'both': raise ValueError(f"{clip['name']} is {clip['kind']} and does not go in {track}")
        if clip['kind'] in ('title', 'picture'): clip['length'] = max(clip['length'], start+long)
        elif start+long > clip['length']: raise ValueError(f"{track}: {clip['name']} has {clip['length']} frames, and {start}+{long} were asked")
        if long <= 0: raise ValueError(f"{track}: {clip['name']} for {long} frames")
        self.tracks[track].append(dict(at=at, long=long, clip=clip, start=start, box=box, opacity=opacity, level=level, fade_in=fade_in, fade_out=fade_out))

    def guide(self, at, words): self.guides.append((at, words))

    def _joined(self, entries, track):
        """In order; the same title again right after itself becomes one longer clip."""
        out = []
        for e in sorted(entries, key=lambda e: e['at']):
            last = out[-1] if out else None
            if last and last['at']+last['long'] > e['at']: raise ValueError(f"{track}: {e['clip']['name']} at {e['at']} is over {last['clip']['name']}, which ends at {last['at']+last['long']}")
            plain = lambda e: not (e['fade_in'] or e['fade_out'] or e['start'] or e['box'] or e['opacity'] is not None)
            if last and last['clip'] is e['clip'] and e['clip']['kind'] == 'title' and last['at']+last['long'] == e['at'] and plain(last) and plain(e): last['long'] += e['long']; e['clip']['length'] = max(e['clip']['length'], last['long']); continue
            out.append(dict(e))
        return out

    def write(self, name, sequence=None):
        """folder/name.kdenlive; gives the length in frames."""
        fps, (W, H) = self.fps, self.size; P = lambda **k: ''.join(f'<property name="{a.replace("__", ":").replace("_dot_", ".")}">{escape(str(v))}</property>' for a, v in k.items())
        if not any(self.tracks.values()): raise ValueError('nothing was put in any track')
        tracks = {t: self._joined(e, t) for t, e in self.tracks.items()}; end = max(e['at']+e['long'] for t in tracks.values() for e in t); u = '{'+str(uuid.uuid5(uuid.NAMESPACE_URL, name))+'}'; out = []; add = out.append
        clock = lambda n: f'{n//fps//3600:02}:{n//fps//60 % 60:02}:{n//fps % 60:02}:{n % fps:02}'; stamp = lambda n: f'{n//fps//3600:02}:{n//fps//60 % 60:02}:{n/fps % 60:06.3f}'
        add(f'<?xml version="1.0" encoding="utf-8"?>\n<mlt LC_NUMERIC="C" producer="main_bin" version="7.22.0">\n<profile description="{H}p {fps} fps" width="{W}" height="{H}" progressive="1" sample_aspect_num="1" sample_aspect_den="1" display_aspect_num="{W}" display_aspect_den="{H}" frame_rate_num="{fps}" frame_rate_den="1" colorspace="709"/>')
        add(f'<producer id="black" in="0" out="{end+100000}">'+P(length=2147483647, eof='continue', resource='black', aspect_ratio=1, mlt_service='color', kdenlive__playlistid='black_track', mlt_image_format='rgba', set_dot_test_audio=0)+'</producer>')

        def producer(c, id_, sound=None):
            both = dict(length=c['length'], eof='pause', kdenlive__folderid=c['bin'], kdenlive__id=c['id'], kdenlive__clipname=c['name'], kdenlive__clip_type={'both': 0, 'audio': 1}.get(c['kind'], 2)); part = {}
            if c['kind'] == 'title': add(f'<producer id="{id_}" in="0" out="{c["length"]-1}">'+P(**both, resource='', mlt_service='kdenlivetitle', aspect_ratio=1, seekable=1, meta_dot_media_dot_progressive=1, kdenlive__duration=clock(c['length']), xmldata=c['xml'], force_reload=0)+'</producer>'); return
            if c['kind'] == 'picture': add(f'<producer id="{id_}" in="0" out="{c["length"]-1}">'+P(**both, resource=c['path'], mlt_service='qimage', ttl=25, aspect_ratio=1, seekable=1, kdenlive__duration=clock(c['length']))+'</producer>'); return
            if c['kind'] == 'both' and sound is not None: part = dict(set_dot_test_audio=0 if sound else 1, set_dot_test_image=1 if sound else 0)
            add(f'<chain id="{id_}" out="{c["length"]-1}">'+P(**both, resource=c['path'], mlt_service='avformat-novalidate', seekable=1, audio_index=c['streams']['audio'] if c['kind'] != 'video' else -1, video_index=c['streams']['video'] if c['kind'] != 'audio' else -1, **part)+'</chain>')

        def points(v): return v if isinstance(v, list) else [(0, v)]

        def at_frame(v, n):
            """What a list of points is worth at a frame: straight between two of them."""
            if n <= v[0][0] or len(v) == 1: return v[0][1]
            if n >= v[-1][0]: return v[-1][1]
            (i, x), (j, y) = next((a, b) for a, b in zip(v, v[1:]) if a[0] <= n <= b[0]); k = (n-i)/(j-i); mid = lambda x, y: x+(y-x)*k
            return tuple(map(mid, x, y)) if isinstance(x, tuple) else mid(x, y)

        for t, (track, entries) in enumerate(tracks.items()):
            sound = track in self.sound
            for i, c in {e['clip']['id']: e['clip'] for e in entries}.items(): producer(c, f't{t}c{i}', sound)
            add(f'<playlist id="p{t}a">'+(P(kdenlive__audio_track=1) if sound else '')); at = 0
            for k, e in enumerate(entries):
                if e['at'] > at: add(f'<blank length="{e["at"]-at}"/>')
                a, b = e['start'], e['start']+e['long']-1; add(f'<entry producer="t{t}c{e["clip"]["id"]}" in="{a}" out="{b}">'+P(kdenlive__id=e['clip']['id'])); at = e['at']+e['long']
                if not sound and (e['box'] or e['opacity'] is not None):
                    box, seen = points(e['box'] or (0, 0, W, H)), points(1 if e['opacity'] is None else e['opacity']); when = sorted({n for n, _ in box+seen})
                    add(f'<filter id="f{t}r{k}" in="{a}" out="{b}">'+P(rotate_center=1, mlt_service='qtblend', kdenlive_id='qtblend', rect=';'.join(f'{stamp(n)}={" ".join(f"{x:g}" for x in at_frame(box, n))} {at_frame(seen, n):.6f}' for n in when), rotation='00:00:00.000=0', compositing=0, distort=0, kdenlive__collapsed=0)+'</filter>')
                if sound and e['level'] is not None: add(f'<filter id="f{t}v{k}" in="{a}" out="{b}">'+P(window=75, max_gain='20dB', mlt_service='volume', kdenlive_id='volume', level=';'.join(f'{stamp(n)}={x:g}' for n, x in points(e['level'])), kdenlive__collapsed=0)+'</filter>')
                for what, long, i, o, g in (('fadein', e['fade_in'], a, a+e['fade_in']-1, (0, 1)), ('fadeout', e['fade_out'], b-e['fade_out']+1, b, (1, 0))):
                    if not sound and long: add(f'<filter id="f{t}{what}{k}" in="{i}" out="{o}">'+P(mlt_service='brightness', kdenlive_id=dict(fadein='fade_from_black', fadeout='fade_to_black')[what], start=1, level=1, alpha=f'0={g[0]};-1={g[1]}', kdenlive__collapsed=0)+'</filter>')
                    if sound and long: add(f'<filter id="f{t}{what}{k}" in="{i}" out="{o}">'+P(window=75, max_gain='20dB', mlt_service='volume', kdenlive_id=what, gain=g[0], end=g[1], kdenlive__collapsed=0)+'</filter>')
                add('</entry>')
            add('</playlist>'); add(f'<playlist id="p{t}b">'+(P(kdenlive__audio_track=1) if sound else '')+'</playlist>'); hide = 'video' if sound else 'audio'
            add(f'<tractor id="t{t}" in="0" out="{end-1}">'+(P(kdenlive__audio_track=1) if sound else '')+P(kdenlive__trackheight=62, kdenlive__timeline_active=1, kdenlive__collapsed=0, kdenlive__track_name=track, kdenlive__thumbs_format='')+f'<track hide="{hide}" producer="p{t}a"/><track hide="{hide}" producer="p{t}b"/></tractor>')
        n = len(tracks); guides = json.dumps([dict(comment=c, pos=p, type=0) for p, c in sorted(self.guides)], ensure_ascii=False)
        add(f'<tractor id="{u}" in="0" out="{end-1}">'+P(kdenlive__uuid=u, kdenlive__clipname=sequence or name, **{'kdenlive__sequenceproperties_dot_'+a: v for a, v in dict(hasAudio=1, hasVideo=1, activeTrack=n-1, tracksCount=n, tracks=n, documentuuid=u, verticalzoom=1, zoom=11, position=0, scrollPos=0, groups='[]', guides=guides).items()},
            kdenlive__duration=clock(end), kdenlive__maxduration=end, kdenlive__producer_type=17, kdenlive__id=3, kdenlive__clip_type=0, kdenlive__folderid=2)+'<track producer="black"/>'+''.join(f'<track producer="t{t}"/>' for t in range(n)))
        for t, track in enumerate(tracks, 1):
            how = dict(mlt_service='mix', kdenlive_id='mix', accepts_blanks=1, sum=1) if track in self.sound else dict(mlt_service='qtblend', compositing=0, distort=0, rotate_center=0); add(f'<transition id="x{t}">'+P(a_track=0, b_track=t, internal_added=237, always_active=1, **how)+'</transition>')
        add('</tractor>')
        for c in self.clips.values(): producer(c, f'bin{c["id"]}')
        add('<playlist id="main_bin">'+P(**{'kdenlive__folder_dot_-1_dot_2': 'Sequences', 'kdenlive__sequenceFolder': 2}, **{f'kdenlive__folder_dot_-1_dot_{i}': b for b, i in self.bins.items()},
            **{'kdenlive__docproperties_dot_'+a: v for a, v in dict(audioChannels=2, compositing=1, documentid=uuid.uuid5(uuid.NAMESPACE_URL, name).int % 10**13, enableproxy=0, generateproxy=0, kdenliveversion='23.08.5', profile=f'atsc_1080p_{fps}' if (W, H) == (1920, 1080) else '', uuid=u, version=1.1, opensequences=u, activetimeline=u).items()}, xml_retain=1))
        add(f'<entry producer="{u}" in="0" out="0"/>'+''.join(f'<entry producer="bin{c["id"]}" in="0" out="{c["length"]-1}"/>' for c in self.clips.values())+'</playlist>')
        add(f'<tractor id="project" in="0" out="{end-1}">'+P(kdenlive__projectTractor=1)+f'<track producer="{u}" in="0" out="{end-1}"/></tractor>\n</mlt>'); self.folder.mkdir(parents=True, exist_ok=True); (self.folder/f'{name}.kdenlive').write_text('\n'.join(out), encoding='utf-8'); return end


def film(path, frames, size, fps):
    """Pictures one after the other (bytes of RGBA, or Pillow's), as a clip with a transparent background, to go over the others."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    v = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{size[0]}x{size[1]}', '-r', str(fps), '-i', '-', '-c:v', 'qtrle', '-pix_fmt', 'argb', str(path)], stdin=subprocess.PIPE)
    for f in frames: v.stdin.write(f if isinstance(f, bytes) else f.convert('RGBA').tobytes())
    v.stdin.close()
    if v.wait(): raise RuntimeError(f'ffmpeg failed: {path}')


def check(path, frames=(), out=None, window=False):
    """What a project lacks; photographs of some of its frames; and of the window of Kdenlive with it open."""
    from xml.dom import minidom
    path = Path(path).resolve(); d = minidom.parse(str(path)); missing, fonts, words = set(), set(), lambda p: p.firstChild.data if p.firstChild else ''; end = 0
    for p in d.getElementsByTagName('property'):
        if p.getAttribute('name') == 'resource' and re.search(r'\.\w{2,5}$', words(p)) and not (path.parent/words(p)).exists(): missing.add(words(p))
        if p.getAttribute('name') == 'resource' and words(p).startswith('/'): print('absolute path, which breaks when the folder moves:', words(p))
        if p.getAttribute('name') == 'xmldata': fonts |= {c.getAttribute('font') for c in minidom.parseString(words(p).encode()).getElementsByTagName('content') if c.getAttribute('font')}
        if p.getAttribute('name') == 'kdenlive:maxduration': end = max(end, int(words(p)))
    here = {f.strip() for l in subprocess.run(['fc-list', ':', 'family'], capture_output=True, text=True).stdout.replace('\\', '').splitlines() for f in l.split(',')} if shutil.which('fc-list') else None
    print('frames:', end); print('missing files:', sorted(missing) or 'none'); print('fonts:', ', '.join(f+('' if here is None or f in here else ' (NOT INSTALLED HERE)') for f in sorted(fonts)) or 'none')
    out = Path(out or '.').resolve(); out.mkdir(parents=True, exist_ok=True); far = [f for f in frames if not 0 <= f < end]
    if far: raise SystemExit(f'there is no frame {far}: they go from 0 to {end-1}')
    hidden = ['xvfb-run', '-a', '-s', '-screen 0 1920x1080x24']
    if frames and not shutil.which('melt'): print('no melt here: no photographs')
    elif frames:
        shots = []
        for f in frames:
            shots.append(out/f'{path.stem}-{f:06}.png')
            subprocess.run([*([] if os.environ.get('DISPLAY') else hidden), 'melt', str(path), f'in={f}', f'out={f}', '-consumer', f'avformat:{shots[-1]}', 'vcodec=png', 'f=image2', 'update=1', 'an=1'], cwd=path.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90, check=True)
        try: from PIL import Image
        except ImportError: print(*shots, sep='\n')
        else:
            across = 2 if len(shots) < 5 else 3; small = [Image.open(f).convert('RGB') for f in shots]; w = 1800//across; h = w*small[0].height//small[0].width; sheet = Image.new('RGB', (across*(w+6), -(-len(small)//across)*(h+6)), (90, 90, 90))
            for i, im in enumerate(small): sheet.paste(im.resize((w, h), Image.LANCZOS), (i % across*(w+6), i//across*(h+6)))
            sheet.save(out/f'{path.stem}-sheet.png'); print(f'{len(shots)} photographs, and all of them, in this order, in {out}/{path.stem}-sheet.png')
    if window:
        need = [x for x in ('kdenlive', 'xvfb-run', 'xdotool', 'import') if not shutil.which(x)]
        if need: print('the window needs', ', '.join(need))
        else:                                                                                    # a home of its own, and a copy: neither the settings nor the project of anybody is touched
            with tempfile.TemporaryDirectory() as home:
                copy = path.with_name(f'.{path.stem}-check.kdenlive'); shutil.copy(path, copy); photo = out/f'{path.stem}-window.png'
                script = f'mkdir -m 700 "$HOME/run"; kdenlive "$0" >/dev/null 2>&1 & k=$!; for i in $(seq 40); do sleep 1; xdotool search --name "check.*Kdenlive" >/dev/null 2>&1 && break; done; sleep 6; import -window root "$1"; kill -9 $k'
                env = {k: v for k, v in os.environ.items() if k not in ('DISPLAY', 'WAYLAND_DISPLAY')}; env.update(HOME=home, XDG_RUNTIME_DIR=f'{home}/run', QT_QPA_PLATFORM='xcb')
                try: subprocess.run([*hidden, 'bash', '-c', script, str(copy), str(photo)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
                finally: copy.unlink()
                print('the window:', photo if photo.exists() else 'no photograph came out')
    return not missing


def pack(folder):
    """The folder as a zip, with its name inside it; what is already compressed is only stored."""
    folder = Path(folder).resolve(); out = folder.with_name(folder.name+'.zip')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(f for f in folder.rglob('*') if f.is_file() and not any(p.startswith('.') or p == '__pycache__' for p in f.relative_to(folder).parts)):
            z.write(f, Path(folder.name)/f.relative_to(folder), zipfile.ZIP_STORED if f.suffix in ('.mp4', '.flac', '.png', '.jpg', '.webp', '.ogg', '.mp3') else None)
    print(f'{out}  {out.stat().st_size/2**20:.0f} MB')


if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = a.add_subparsers(dest='what', required=True)
    c = sub.add_parser('check'); c.add_argument('project'); c.add_argument('--frames', type=int, nargs='+', default=[]); c.add_argument('--out'); c.add_argument('--window', action='store_true'); sub.add_parser('zip').add_argument('folder'); a = a.parse_args()
    if a.what == 'zip': pack(a.folder)
    else: sys.exit(not check(a.project, a.frames, a.out, a.window))
