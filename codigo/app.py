import glob
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import uuid
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
import yt_dlp

if getattr(sys, "frozen", False):
    BASE = Path(sys._MEIPASS)
    DATA = Path(os.environ.get("APPDATA", Path.home())) / "lila"
else:
    BASE = Path(__file__).resolve().parent
    DATA = BASE / "data"
DATA.mkdir(exist_ok=True)
HIST_FILE = DATA / "historial.json"
CONF_FILE = DATA / "ajustes.json"
PORT = 7377
VERSION = "1.2.1"
REPO = "ysc-studio/Lila"
LATEST_URL = f"https://github.com/{REPO}/releases/latest/download/latest.json"
DOWNLOAD_PREFIX = f"https://github.com/{REPO}/releases/download/"
updating = threading.Lock()

app = Flask(__name__, static_folder=None)
lock = threading.Lock()
slots = threading.Semaphore(2)
jobs: dict[str, dict] = {}


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def default_folder():
    d = Path.home() / "Downloads" / "lila"
    return str(d)


def get_conf():
    c = load_json(CONF_FILE, {})
    c.setdefault("folder", default_folder())
    return c


def find_ffmpeg():
    if shutil.which("ffmpeg"):
        return None
    la = os.environ.get("LOCALAPPDATA", "")
    cands = [os.path.join(la, "Microsoft", "WinGet", "Links", "ffmpeg.exe")]
    cands += glob.glob(os.path.join(la, "Microsoft", "WinGet", "Packages", "*FFmpeg*", "*", "bin", "ffmpeg.exe"))
    cands += [str(BASE / "ffmpeg" / "ffmpeg.exe"), r"C:\ffmpeg\bin\ffmpeg.exe"]
    for c in cands:
        if os.path.isfile(c):
            return os.path.dirname(c)
    return None


def find_deno():
    found = shutil.which("deno")
    if found:
        return found
    la = os.environ.get("LOCALAPPDATA", "")
    cands = [os.path.join(la, "Microsoft", "WinGet", "Links", "deno.exe")]
    cands += glob.glob(os.path.join(la, "Microsoft", "WinGet", "Packages", "DenoLand.Deno*", "deno.exe"))
    cands += [os.path.join(str(Path.home()), ".deno", "bin", "deno.exe")]
    return next((c for c in cands if os.path.isfile(c)), None)


def detect_tools():
    global FFMPEG_DIR, HAS_FFMPEG, DENO, HAS_JS
    FFMPEG_DIR = find_ffmpeg()
    HAS_FFMPEG = bool(FFMPEG_DIR or shutil.which("ffmpeg"))
    DENO = find_deno()
    HAS_JS = bool(DENO or shutil.which("node"))


detect_tools()


def base_opts():
    o = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "windowsfilenames": True,
        "retries": 5,
        "fragment_retries": 5,
        "concurrent_fragment_downloads": 4,
    }
    if FFMPEG_DIR:
        o["ffmpeg_location"] = FFMPEG_DIR
    if DENO:
        o["js_runtimes"] = {"deno": {"path": DENO}}
    elif shutil.which("node"):
        o["js_runtimes"] = {"node": {}}
    return o


def add_history(entry):
    with lock:
        h = load_json(HIST_FILE, [])
        h.insert(0, entry)
        save_json(HIST_FILE, h[:1000])


@app.before_request
def only_local():
    if request.host.split(":")[0] not in ("127.0.0.1", "localhost"):
        return jsonify(error="Pedido no permitido"), 403
    origin = request.headers.get("Origin")
    if request.method not in ("GET", "HEAD") and origin and origin != f"http://{request.host}":
        return jsonify(error="Pedido no permitido"), 403


@app.post("/api/info")
def api_info():
    url = (request.json or {}).get("url", "").strip()
    if not url:
        return jsonify(error="Falta el link"), 400
    opts = base_opts() | {"skip_download": True, "extract_flat": "in_playlist"}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        return jsonify(error=clean_err(e)), 400

    if info.get("_type") == "playlist":
        entries = [x for x in (info.get("entries") or []) if x]
        return jsonify(
            playlist=True,
            title=info.get("title"),
            channel=info.get("uploader") or info.get("channel"),
            count=len(entries),
            thumb=(entries[0].get("thumbnails") or [{}])[-1].get("url") if entries else None,
            heights=[4320, 2160, 1440, 1080, 720, 480, 360],
            url=url,
        )

    heights = {}
    best_abr = 0
    for f in info.get("formats") or []:
        h = f.get("height")
        if f.get("vcodec") not in (None, "none") and h:
            cur = heights.setdefault(h, {"h": h, "fps": 0, "hdr": False, "size": 0})
            cur["fps"] = max(cur["fps"], int(f.get("fps") or 0))
            if (f.get("dynamic_range") or "SDR") != "SDR":
                cur["hdr"] = True
            size = f.get("filesize") or f.get("filesize_approx") or 0
            cur["size"] = max(cur["size"], size)
        if f.get("acodec") not in (None, "none") and f.get("vcodec") in (None, "none"):
            best_abr = max(best_abr, f.get("abr") or 0)
    return jsonify(
        playlist=False,
        title=info.get("title"),
        channel=info.get("uploader") or info.get("channel"),
        duration=info.get("duration"),
        thumb=info.get("thumbnail"),
        views=info.get("view_count"),
        heights=sorted(heights.values(), key=lambda x: -x["h"]),
        abr=round(best_abr),
        url=info.get("webpage_url") or url,
    )


def clean_err(e):
    s = str(e)
    s = s.replace("ERROR: ", "")
    if "[youtube]" in s and ":" in s:
        s = s.split(":", 2)[-1].strip()
    return s[:300]


VIDEO_CONTAINERS = {"mp4", "mkv", "webm", "mov"}
AUDIO_FORMATS = {"mp3", "wav", "flac", "m4a", "opus", "ogg", "aac"}


def build_opts(job):
    p = job["params"]
    folder = p["folder"]
    Path(folder).mkdir(parents=True, exist_ok=True)
    o = base_opts()
    name = "%(title)s (%(height)sp)" if p["kind"] == "video" else "%(title)s"
    tmpl = name + ".%(ext)s"
    if job["playlist"]:
        tmpl = "%(playlist_title)s/%(playlist_index)03d - " + tmpl
    o["paths"] = {"home": folder, "temp": job["tmp"]}
    o["outtmpl"] = tmpl
    o["noplaylist"] = not job["playlist"]
    o["progress_hooks"] = [lambda d: on_progress(job, d)]
    o["postprocessor_hooks"] = [lambda d: on_post(job, d)]
    pps = []

    if p["kind"] == "audio":
        fmt = p.get("audio_fmt", "mp3")
        q = str(p.get("quality", "best"))
        o["format"] = "bestaudio/best"
        pps.append({
            "key": "FFmpegExtractAudio",
            "preferredcodec": "vorbis" if fmt == "ogg" else fmt,
            "preferredquality": "0" if q == "best" else q,
        })
        if fmt == "wav" and q == "24":
            o["postprocessor_args"] = {"extractaudio": ["-c:a", "pcm_s24le"]}
    else:
        cont = p.get("container", "mp4")
        h = p.get("height", "best")
        codec = p.get("codec", "auto")
        hf = "" if h == "best" else f"[height<={int(h)}]"
        if codec == "h264":
            fmt = f"bv*[vcodec^=avc1]{hf}+ba[ext=m4a]/bv*{hf}+ba/b{hf}"
        elif codec == "vp9":
            fmt = f"bv*[vcodec^=vp09]{hf}+ba/bv*[vcodec^=vp9]{hf}+ba/bv*{hf}+ba/b{hf}"
        elif codec == "av1":
            fmt = f"bv*[vcodec^=av01]{hf}+ba/bv*{hf}+ba/b{hf}"
        elif cont == "webm":
            fmt = f"bv*[ext=webm]{hf}+ba[ext=webm]/bv*{hf}+ba/b{hf}"
        else:
            fmt = f"bv*{hf}+ba/b{hf}"
        o["format"] = fmt
        o["format_sort"] = ["res", "fps", "hdr:12", "vbr", "abr"]
        o["merge_output_format"] = cont if cont != "mov" else "mp4"
        if cont == "mov":
            pps.append({"key": "FFmpegVideoRemuxer", "preferedformat": "mov"})
        if p.get("subs"):
            o["writesubtitles"] = True
            o["subtitleslangs"] = ["es.*", "en.*"]
            pps.append({"key": "FFmpegEmbedSubtitle"})

    if p.get("meta", True):
        pps.append({"key": "FFmpegMetadata", "add_metadata": True})
        can_thumb = p["kind"] == "audio" and p.get("audio_fmt") in {"mp3", "m4a", "flac", "opus", "ogg"}
        can_thumb |= p["kind"] == "video" and p.get("container") in {"mp4", "mkv", "mov"}
        if can_thumb:
            o["writethumbnail"] = True
            pps.append({"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"})
            pps.append({"key": "EmbedThumbnail", "already_have_thumbnail": False})
    o["postprocessors"] = pps
    return o


class Cancelled(Exception):
    pass


def on_progress(job, d):
    if job["cancel"]:
        raise Cancelled()
    info = d.get("info_dict") or {}
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
        done = d.get("downloaded_bytes") or 0
        is_audio = info.get("vcodec") in (None, "none")
        job.update(
            stage="audio" if (is_audio and job["params"]["kind"] == "video") else "bajando",
            pct=(done / total * 100) if total else job.get("pct", 0),
            speed=d.get("speed") or 0,
            eta=d.get("eta"),
            bytes=total,
        )
        if job["playlist"] and info.get("playlist_index"):
            job["item"] = f'{info.get("playlist_index")}/{info.get("n_entries") or "?"}'
            job["current"] = info.get("title")
    elif d["status"] == "finished":
        job.update(pct=100, speed=0, eta=None)


def on_post(job, d):
    if d["status"] == "started":
        job["stage"] = "procesando"
    if d["status"] == "finished":
        fp = (d.get("info_dict") or {}).get("filepath")
        if fp:
            job["file"] = fp


def run_job(job):
    with slots:
        if job["cancel"]:
            finish(job, "cancelado")
            return
        job["stage"] = "bajando"
        try:
            with yt_dlp.YoutubeDL(build_opts(job)) as ydl:
                info = ydl.extract_info(job["url"], download=True)
            if not job["playlist"]:
                req = (info or {}).get("requested_downloads") or []
                if req and req[0].get("filepath"):
                    job["file"] = req[0]["filepath"]
            finish(job, "listo")
        except Cancelled:
            finish(job, "cancelado")
        except Exception as e:
            if job["cancel"]:
                finish(job, "cancelado")
            else:
                job["error"] = clean_err(e)
                finish(job, "error")


def finish(job, status):
    shutil.rmtree(job["tmp"], ignore_errors=True)
    job["status"] = status
    job["stage"] = status
    job["ended"] = time.time()
    size = 0
    f = job.get("file")
    if f and os.path.exists(f):
        size = os.path.getsize(f)
    add_history({
        "id": job["id"],
        "url": job["url"],
        "title": job["title"],
        "thumb": job.get("thumb"),
        "channel": job.get("channel"),
        "desc": job["desc"],
        "kind": job["params"]["kind"],
        "params": job["params"],
        "folder": job["params"]["folder"],
        "file": f,
        "size": size,
        "status": status,
        "error": job.get("error"),
        "at": job["ended"],
        "took": round(job["ended"] - job["created"]),
        "playlist": job["playlist"],
    })


def describe(p):
    if p["kind"] == "audio":
        q = p.get("quality", "best")
        fmt = p.get("audio_fmt", "mp3").upper()
        if fmt == "WAV":
            return f"WAV {'24' if q == '24' else '16'}-bit"
        if fmt == "FLAC":
            return "FLAC"
        return f"{fmt} {'máx' if q == 'best' else q + 'k'}"
    h = p.get("height", "best")
    res = "máx" if h == "best" else f"{h}p"
    codec = "" if p.get("codec", "auto") == "auto" else " " + p["codec"].upper()
    return f"{res} {p.get('container', 'mp4').upper()}{codec}"


@app.post("/api/download")
def api_download():
    b = request.json or {}
    url = (b.get("url") or "").strip()
    if not url:
        return jsonify(error="Falta el link"), 400
    if not HAS_FFMPEG:
        return jsonify(error="Falta ffmpeg. Instalalo con el botón del aviso de arriba."), 400
    p = b.get("params") or {}
    p["kind"] = "audio" if p.get("kind") == "audio" else "video"
    if p["kind"] == "audio" and p.get("audio_fmt") not in AUDIO_FORMATS:
        p["audio_fmt"] = "mp3"
    if p["kind"] == "video" and p.get("container") not in VIDEO_CONTAINERS:
        p["container"] = "mp4"
    p["folder"] = p.get("folder") or get_conf()["folder"]
    c = get_conf()
    c["folder"] = p["folder"]
    c["last"] = {k: v for k, v in p.items() if k != "folder"}
    save_json(CONF_FILE, c)

    jid = uuid.uuid4().hex[:10]
    job = {
        "id": jid, "url": url, "title": b.get("title") or url, "thumb": b.get("thumb"),
        "channel": b.get("channel"), "playlist": bool(b.get("playlist")),
        "params": p, "desc": describe(p), "status": "activo", "stage": "en cola",
        "pct": 0, "speed": 0, "eta": None, "bytes": 0, "cancel": False,
        "created": time.time(), "file": None, "error": None,
        "tmp": os.path.join(tempfile.gettempdir(), "lila", jid),
    }
    jobs[jid] = job
    threading.Thread(target=run_job, args=(job,), daemon=True).start()
    return jsonify(id=jid)


@app.get("/api/jobs")
def api_jobs():
    now = time.time()
    for k in [k for k, j in jobs.items() if j.get("ended") and now - j["ended"] > 8]:
        jobs.pop(k, None)
    return jsonify([{k: v for k, v in j.items() if k != "cancel"} for j in jobs.values()])


@app.post("/api/jobs/<jid>/cancel")
def api_cancel(jid):
    if jid in jobs:
        jobs[jid]["cancel"] = True
    return jsonify(ok=True)


IMG_IN = {".png", ".jpg", ".jpeg", ".jfif", ".gif", ".bmp", ".tif", ".tiff", ".webp", ".avif", ".ico"}
IMG_OUT = {"webp": ".webp", "avif": ".avif", "png": ".png"}
img_slots = threading.Semaphore(max(1, (os.cpu_count() or 2) // 2))


def default_img_folder():
    return str(Path(get_conf()["folder"]) / "imagenes")


def safe_name(name):
    name = os.path.basename(name or "imagen")
    stem = Path(name).stem
    stem = "".join("_" if c in '<>:"/\\|?*' or ord(c) < 32 else c for c in stem).strip(" .")
    return stem or "imagen"


def unique_path(folder, stem, ext):
    p = Path(folder) / (stem + ext)
    n = 1
    while p.exists():
        p = Path(folder) / f"{stem} ({n}){ext}"
        n += 1
    return p


def png_bit_depth(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 24:
        return data[24]
    return 8


def pixels(img):
    if img.mode.startswith("I"):
        return img.convert("I").tobytes()
    return img.convert("RGBA").tobytes()


def convert_image(data, filename, fmt, lossless, keep_meta, skip_bigger, folder):
    from PIL import Image, ImageSequence

    Image.MAX_IMAGE_PIXELS = 400_000_000
    import io
    src = Image.open(io.BytesIO(data))
    src.load()
    animated = getattr(src, "is_animated", False) and getattr(src, "n_frames", 1) > 1
    orig = len(data)

    if lossless and fmt == "avif":
        raise ValueError("AVIF no tiene modo sin pérdida acá; usá WebP o PNG")
    if lossless and fmt != "png" and png_bit_depth(data) == 16:
        raise ValueError("Es un PNG de 16 bits: WebP solo guarda 8 bits y perdería calidad. Elegí PNG.")
    if lossless and fmt != "png" and src.mode in ("I;16", "I;16B", "I;16L", "I", "F"):
        raise ValueError("Tiene más de 8 bits por color: WebP perdería calidad. Elegí PNG.")
    if lossless and src.mode == "CMYK":
        raise ValueError("Está en CMYK (de imprenta): pasarlo a RGB cambia colores. Lo dejo como está.")
    if animated and fmt == "avif":
        raise ValueError("Las animaciones solo van a WebP o PNG")

    meta = {}
    if keep_meta:
        if src.info.get("icc_profile"):
            meta["icc_profile"] = src.info["icc_profile"]
        exif = src.info.get("exif") or (src.getexif().tobytes() if src.getexif() else None)
        if exif:
            meta["exif"] = exif

    img = src
    if img.mode not in ("RGB", "RGBA", "L", "LA") and not (fmt == "png" and img.mode in ("P", "I;16", "I")):
        has_alpha = img.mode in ("PA", "RGBa") or "transparency" in img.info or img.mode.endswith("A")
        img = img.convert("RGBA" if has_alpha else "RGB")

    buf = io.BytesIO()
    if fmt == "webp":
        opts = dict(lossless=True, quality=100, method=6, exact=True) if lossless else dict(quality=95, method=6)
        if animated:
            frames = [f.convert("RGBA") for f in ImageSequence.Iterator(src)]
            frames[0].save(buf, "WEBP", save_all=True, append_images=frames[1:],
                           duration=src.info.get("duration", 100), loop=src.info.get("loop", 0), **opts, **meta)
        else:
            img.save(buf, "WEBP", **opts, **meta)
    elif fmt == "avif":
        img.save(buf, "AVIF", quality=92, subsampling="4:4:4", speed=4, **meta)
    else:
        if animated:
            src.save(buf, "PNG", save_all=True, optimize=True, compress_level=9, **meta)
        else:
            img.save(buf, "PNG", optimize=True, compress_level=9, **meta)
    out = buf.getvalue()

    verified = None
    if lossless:
        back = Image.open(io.BytesIO(out))
        if animated:
            a = [pixels(f.convert("RGBA")) for f in ImageSequence.Iterator(src)]
            b = [pixels(f.convert("RGBA")) for f in ImageSequence.Iterator(back)]
            verified = back.size == src.size and a == b
        else:
            verified = back.size == src.size and pixels(back) == pixels(src)
        if not verified:
            raise ValueError("La verificación píxel a píxel falló; no guardé nada")

    res = {"name": filename, "orig": orig, "size": len(out), "verified": verified, "animated": bool(animated)}
    if skip_bigger and len(out) >= orig:
        res.update(skipped=True, file=None)
        return res
    Path(folder).mkdir(parents=True, exist_ok=True)
    dest = unique_path(folder, safe_name(filename), IMG_OUT[fmt])
    dest.write_bytes(out)
    res.update(skipped=False, file=str(dest))
    return res


@app.post("/api/img/convert")
def api_img_convert():
    f = request.files.get("file")
    if not f:
        return jsonify(error="No llegó ninguna imagen"), 400
    if Path(f.filename or "").suffix.lower() not in IMG_IN:
        return jsonify(error="Ese archivo no es una imagen que pueda leer"), 400
    fmt = request.form.get("fmt", "webp")
    if fmt not in IMG_OUT:
        fmt = "webp"
    lossless = request.form.get("mode", "lossless") != "alta"
    keep_meta = request.form.get("meta", "1") == "1"
    skip_bigger = request.form.get("skip", "1") == "1"
    folder = request.form.get("folder") or get_conf().get("img_folder") or default_img_folder()
    data = f.read()
    try:
        with img_slots:
            res = convert_image(data, f.filename, fmt, lossless, keep_meta, skip_bigger, folder)
    except Exception as e:
        msg = str(e) if isinstance(e, ValueError) else f"No pude abrirla ({type(e).__name__})"
        return jsonify(error=msg), 400
    return jsonify(res)


@app.post("/api/img/settings")
def api_img_settings():
    c = get_conf()
    b = request.json or {}
    c["img"] = {k: b[k] for k in ("fmt", "mode", "meta", "skip") if k in b}
    if b.get("folder"):
        c["img_folder"] = b["folder"]
    save_json(CONF_FILE, c)
    return jsonify(ok=True)


@app.get("/api/history")
def api_history():
    h = load_json(HIST_FILE, [])
    for e in h:
        e["exists"] = bool(e.get("file") and os.path.exists(e["file"]))
    return jsonify(h)


@app.delete("/api/history")
def api_history_clear():
    with lock:
        save_json(HIST_FILE, [])
    return jsonify(ok=True)


@app.delete("/api/history/<hid>")
def api_history_del(hid):
    with lock:
        h = [e for e in load_json(HIST_FILE, []) if e.get("id") != hid]
        save_json(HIST_FILE, h)
    return jsonify(ok=True)


@app.get("/api/config")
def api_config():
    c = get_conf()
    c.setdefault("img_folder", default_img_folder())
    c["ffmpeg"] = HAS_FFMPEG
    c["js"] = HAS_JS
    c["version"] = VERSION
    return jsonify(c)


@app.post("/api/config")
def api_config_set():
    c = get_conf()
    b = request.json or {}
    if b.get("folder"):
        c["folder"] = b["folder"]
    if b.get("lang") in ("es", "en"):
        c["lang"] = b["lang"]
    save_json(CONF_FILE, c)
    return jsonify(c)


@app.post("/api/pick-folder")
def api_pick():
    key = "img_folder" if (request.json or {}).get("key") == "img" else "folder"
    start = (request.json or {}).get("start") or get_conf().get(key) or get_conf()["folder"]
    result = {}

    def ask():
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        result["path"] = filedialog.askdirectory(
            initialdir=start if os.path.isdir(start) else str(Path.home()),
            title="Choose where to save" if get_conf().get("lang") == "en" else "Elegí dónde guardar",
            parent=root)
        root.destroy()

    t = threading.Thread(target=ask)
    t.start()
    t.join()
    path = result.get("path")
    if path:
        path = os.path.normpath(path)
        c = get_conf()
        c[key] = path
        save_json(CONF_FILE, c)
    return jsonify(path=path or None)


@app.post("/api/open")
def api_open():
    b = request.json or {}
    target = b.get("path") or ""
    if b.get("select") and os.path.exists(target):
        subprocess.Popen(["explorer", "/select,", os.path.normpath(target)])
    elif os.path.isfile(target) or os.path.isdir(target):
        os.startfile(target)
    else:
        folder = os.path.dirname(target) if target else get_conf()["folder"]
        if os.path.isdir(folder):
            os.startfile(folder)
        else:
            return jsonify(error="Ya no existe"), 404
    return jsonify(ok=True)


deps = {"running": False, "current": None, "error": None}
deps_lock = threading.Lock()


def find_winget():
    local = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps" / "winget.exe"
    return shutil.which("winget") or (str(local) if local.exists() else None)


def install_deps(winget, missing):
    try:
        for name, package in missing:
            deps["current"] = name
            subprocess.run(
                [winget, "install", "--id", package, "-e", "--source", "winget", "--silent",
                 "--disable-interactivity", "--accept-source-agreements", "--accept-package-agreements"],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=900)
            detect_tools()
            if not (HAS_FFMPEG if name == "ffmpeg" else HAS_JS):
                deps["error"] = "No se pudo instalar. Revisá tu conexión y probá de nuevo."
                return
    except Exception:
        deps["error"] = "No se pudo instalar. Revisá tu conexión y probá de nuevo."
    finally:
        deps.update(running=False, current=None)


@app.get("/api/deps")
def api_deps():
    return jsonify(deps | {"ffmpeg": HAS_FFMPEG, "js": HAS_JS})


@app.post("/api/deps")
def api_deps_install():
    with deps_lock:
        if deps["running"]:
            return jsonify(ok=True)
        detect_tools()
        missing = [(n, p) for n, p, ok in (("ffmpeg", "Gyan.FFmpeg", HAS_FFMPEG),
                                           ("Deno", "DenoLand.Deno", HAS_JS)) if not ok]
        if not missing:
            return jsonify(ok=True)
        winget = find_winget()
        if not winget:
            return jsonify(error="Tu Windows no tiene winget. Instalá «Instalador de aplicación» desde Microsoft Store."), 400
        deps.update(running=True, current=missing[0][0], error=None)
    threading.Thread(target=install_deps, args=(winget, missing), daemon=True).start()
    return jsonify(ok=True)


def quit_soon():
    threading.Timer(0.5, lambda: os._exit(0)).start()


@app.post("/api/quit")
def api_quit():
    quit_soon()
    return jsonify(ok=True)


def version_tuple(text):
    parts = str(text).strip().lstrip("vV").split(".")
    if not all(p.isdigit() for p in parts):
        return ()
    return tuple(int(p) for p in (parts + ["0", "0"])[:3])


def is_installed():
    return getattr(sys, "frozen", False) and Path(sys.executable).with_name("unins000.exe").exists()


def latest_release():
    req = urllib.request.Request(LATEST_URL, headers={"User-Agent": "lila"})
    with urllib.request.urlopen(req, timeout=8) as r:
        data = json.loads(r.read().decode("utf-8-sig"))
    version = str(data.get("version", ""))
    wanted = "lila-setup.exe" if is_installed() else "lila.exe"
    sha = data.get("files", {}).get(wanted)
    asset = {"browser_download_url": f"{DOWNLOAD_PREFIX}v{version}/{wanted}", "digest": f"sha256:{sha}"} if sha else None
    return version, asset


def newer_asset():
    tag, asset = latest_release()
    if asset and version_tuple(tag) > version_tuple(VERSION):
        return tag.lstrip("vV"), asset
    return None, None


def download_verified(asset, dest):
    url = asset.get("browser_download_url", "")
    digest = asset.get("digest") or ""
    if not url.startswith(DOWNLOAD_PREFIX) or not digest.startswith("sha256:"):
        raise ValueError("No pude verificar la actualización")
    sha = hashlib.sha256()
    req = urllib.request.Request(url, headers={"User-Agent": "lila"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as out:
        while chunk := r.read(1 << 16):
            sha.update(chunk)
            out.write(chunk)
    if sha.hexdigest() != digest.split(":", 1)[1].lower():
        dest.unlink(missing_ok=True)
        raise ValueError("No pude verificar la actualización")


def launch(args):
    env = os.environ | {"PYINSTALLER_RESET_ENVIRONMENT": "1"}
    subprocess.Popen(args, env=env, close_fds=True)


def apply_portable(asset):
    exe = Path(sys.executable)
    new = exe.with_name(exe.stem + ".new.exe")
    old = exe.with_name(exe.stem + ".old.exe")
    download_verified(asset, new)
    old.unlink(missing_ok=True)
    exe.rename(old)
    try:
        new.rename(exe)
        launch([str(exe), "--updated", "--no-window"])
    except OSError:
        old.replace(exe)
        raise


def apply_installed(asset):
    setup = Path(tempfile.gettempdir()) / "lila-setup.exe"
    download_verified(asset, setup)
    launch([str(setup), "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART"])


@app.get("/api/update")
def api_update_check():
    if not getattr(sys, "frozen", False):
        return jsonify(latest=None)
    try:
        latest, _ = newer_asset()
    except Exception:
        latest = None
    return jsonify(latest=latest)


@app.post("/api/update")
def api_update_apply():
    if not getattr(sys, "frozen", False):
        return jsonify(error="No hay actualización disponible"), 400
    if any(j["status"] == "activo" for j in list(jobs.values())):
        return jsonify(error="Esperá a que terminen las descargas"), 400
    if not updating.acquire(blocking=False):
        return jsonify(error="Ya se está actualizando"), 409
    try:
        latest, asset = newer_asset()
        if not asset:
            return jsonify(error="No hay actualización disponible"), 400
        (apply_installed if is_installed() else apply_portable)(asset)
    except ValueError as e:
        return jsonify(error=str(e)), 400
    except Exception:
        return jsonify(error="No se pudo actualizar. Probá de nuevo más tarde."), 500
    finally:
        updating.release()
    quit_soon()
    return jsonify(latest=latest)


def clean_after_update():
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable)
        for name in (exe.stem + ".old.exe", exe.stem + ".new.exe"):
            try:
                exe.with_name(name).unlink(missing_ok=True)
            except OSError:
                pass


@app.get("/")
def index():
    return send_from_directory(BASE / "ui", "index.html")


@app.get("/<path:p>")
def static_files(p):
    return send_from_directory(BASE / "ui", p)


def is_lila(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/config", timeout=1.5) as r:
            d = json.loads(r.read().decode("utf-8"))
        return "folder" in d and "ffmpeg" in d
    except Exception:
        return False


def can_bind(port):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def pick_port():
    for port in [PORT, *range(38170, 38200)]:
        if is_lila(port):
            return port, True
        if can_bind(port):
            return port, False
    return 0, False


def open_window(port):
    url = f"http://127.0.0.1:{port}"
    edge_paths = [
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
    ]
    for e in edge_paths:
        if os.path.isfile(e):
            subprocess.Popen([e, f"--app={url}", "--window-size=1180,820"])
            return
    webbrowser.open(url)


if __name__ == "__main__":
    no_window = "--no-window" in sys.argv
    if "--updated" in sys.argv:
        for _ in range(20):
            time.sleep(1)
            if not is_lila(PORT):
                break
    clean_after_update()
    port, running = pick_port()
    if running:
        if not no_window:
            open_window(port)
        sys.exit(0)
    if port == 0:
        with socket.socket() as s_:
            s_.bind(("127.0.0.1", 0))
            port = s_.getsockname()[1]
    if not no_window:
        threading.Timer(0.8, open_window, args=(port,)).start()
    app.run(host="127.0.0.1", port=port, threaded=True, use_reloader=False)
