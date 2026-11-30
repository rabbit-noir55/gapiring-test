#!/usr/bin/env python3
"""Gapiring v1/v2 sintez skripti (CI yoki lokal).

Har bir chaqiruv bitta versiya + bitta model uchun ishlaydi:
    python synth.py --version 1 --model edge
    python synth.py --version 2 --model large --texts a

Natija: outputs/*.wav va results.jsonl (har bir fayl uchun vaqt/hajm).
"""

import argparse
import json
import os
import time
import wave
from pathlib import Path

TEXTS = {
    "a": "Assalomu alaykum, bu Gapiring ovoz sinovi.",
    "b": "Bugun ob-havo yaxshi, kechqurun Payme orqali to'lov qilaman.",
    "c": "Men dasturchiman va CRM tizimi ustida ishlayapman.",
    "d": "Salom Davronbek men ishga tayyorman",
    "e": "Men Minimax sizning ovozli yordamchiggiz",
    "f": "Men Minimaks sizning ovozli yordamchiggiz",
    "g": "Men minimak sizning ovozli yordamchigiz",
    "h": "Men Minimaks sizning ovozli yordamchingiz",
    "i": "Men Minimaks, sizning ovozli yordamchingiz.",
    "j": "Men Minimaks. Sizning ovozli yordamchingiz.",
    "k": "Men Minimaks [pause] sizning ovozli yordamchingiz.",
}
VOICES = ("f1", "m1")


def wav_info(path):
    with wave.open(str(path), "rb") as w:
        frames, rate = w.getnframes(), w.getframerate()
    return rate, frames / float(rate)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, choices=("1", "2"))
    ap.add_argument("--model", default="edge", choices=("edge", "large", "nano"))
    ap.add_argument("--texts", default="a,b,c", help="vergul bilan: a,b,c")
    ap.add_argument("--voices", default="f1,m1")
    ap.add_argument("--outdir", default="outputs")
    ap.add_argument("--results", default="results.jsonl")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--no-warmup", action="store_true")
    ap.add_argument("--pace", choices=("slow", "fast"))
    ap.add_argument("--tag", default="", help="fayl nomiga qo'shimcha, masalan _slow")
    args = ap.parse_args()

    # MUHIM: gapiring'ni onnxruntime'dan oldin import qilish tavsiya etiladi
    from gapiring import Gapiring, __version__

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    keys = [t.strip() for t in args.texts.split(",") if t.strip()]
    voices = [v.strip() for v in args.voices.split(",") if v.strip()]
    for k in keys:
        if k not in TEXTS:
            raise SystemExit(f"noma'lum matn kaliti: {k}")

    t0 = time.perf_counter()
    # V1: ingliz so'zlari uchun dictionary=True (Payme, CRM).
    # V2: dictionary parametri yo'q/kerak emas.
    if args.version == "1":
        tts = Gapiring(args.model, threads=args.threads, dictionary=True)
        dictionary = True
    else:
        tts = Gapiring(args.model, threads=args.threads)
        dictionary = False
    load_s = time.perf_counter() - t0

    meta = {
        "version": int(args.version),
        "package_version": __version__,
        "model": args.model,
        "dictionary": dictionary,
        "load_seconds": round(load_s, 2),
        "python": os.sys.version.split()[0],
    }
    print("META", json.dumps(meta, ensure_ascii=False), flush=True)

    if not args.no_warmup:
        warm = outdir / "_warmup.wav"
        tts.save(str(warm), "Salom.", voice="f1")
        warm.unlink(missing_ok=True)
        print(f"warmup tugadi ({time.perf_counter() - t0:.1f} s)", flush=True)

    with open(args.results, "a", encoding="utf-8") as res:
        for key in keys:
            text = TEXTS[key]
            for voice in voices:
                suffix = "" if args.model == "edge" else f"_{args.model}"
                name = f"v{args.version}_{voice}_{key}{suffix}{args.tag}.wav"
                path = outdir / name
                started = time.perf_counter()
                marks = {"pace": args.pace} if args.pace and args.version == "2" else {}
                speech_s = tts.save(str(path), text, voice=voice, **marks)
                wall_s = time.perf_counter() - started
                rate, dur_s = wav_info(path)
                row = {
                    **meta,
                    "voice": voice,
                    "text_key": key,
                    "text": text,
                    "file": name,
                    "synth_seconds": round(wall_s, 2),
                    "speech_seconds": round(float(speech_s), 2),
                    "wav_seconds": round(dur_s, 2),
                    "sample_rate": rate,
                    "bytes": path.stat().st_size,
                }
                res.write(json.dumps(row, ensure_ascii=False) + "\n")
                res.flush()
                print(f"OK {name}  {wall_s:.2f}s  {path.stat().st_size / 1024:.0f} KB", flush=True)


if __name__ == "__main__":
    main()
