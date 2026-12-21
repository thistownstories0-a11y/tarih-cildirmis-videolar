"""Bitmiş videoya gerçek ortam sesleri ve efektler ekler (sesi bozmadan, düşük seviyede).

Kullanım:
  python ses_karistir.py girdi.mp4 cikti.mp4 ortam=ses/wind.ogg:-22 efekt=yol/doorOpen_1.ogg@3.2:-12 ...
  ortam=DOSYA:dB      -> tüm video boyunca döngüde çalar
  efekt=DOSYA@sn:dB   -> verilen saniyede bir kez çalar
"""
import subprocess
import sys

src, dst, *specs = sys.argv[1:]
inputs, filters, labels = ["-i", src], [], ["[0:a]"]
for n, s in enumerate(specs, 1):
    kind, rest = s.split("=", 1)
    path, db = rest.rsplit(":", 1)
    if kind == "ortam":
        inputs += ["-stream_loop", "-1", "-i", path]
        filters.append(f"[{n}:a]volume={db}dB[a{n}]")
    else:
        path, at = path.split("@")
        inputs += ["-i", path]
        ms = int(float(at) * 1000)
        filters.append(f"[{n}:a]adelay={ms}|{ms},volume={db}dB[a{n}]")
    labels.append(f"[a{n}]")
mix = ";".join(filters) + f";{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", mix, "-map", "0:v", "-map", "[out]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", dst], check=True)
