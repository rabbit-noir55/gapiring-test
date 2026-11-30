#!/usr/bin/env python3
"""A/B tinglash: v1 va v2 fayllarini ketma-ket ijro etadi.

Ishlatish (Windows):
    python play.py                 # hamma fayl, A/B tartibda
    python play.py --voice f1      # faqat f1
    python play.py --text a        # faqat "a" matni
    python play.py --model edge    # faqat edge modeli
    python play.py --no-pause      # pauzasiz

Tartib: bir xil matn + ovoz uchun avval V1, keyin V2 (A/B).
Har bir fayldan oldin konsolga "V1 f1 matn a" kabi nom chiqadi,
fayllar orasida 1 soniya pauza bo'ladi.
"""

import argparse
import os
import platform
import re
import sys
import time

OUTPUTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")

VOICE_NAMES = {"f1": "f1 (ayol)", "m1": "m1 (erkak)"}
TEXT_NAMES = {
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

# v1_f1_a.wav / v2_f1_a_large.wav
PATTERN = re.compile(r"^v(?P<ver>[12])_(?P<voice>f1|m1)_(?P<text>[a-z])"
                     r"(?:_(?P<model>edge|large))?(?:_(?P<tag>slow|fast))?\.wav$", re.IGNORECASE)


def collect():
    if not os.path.isdir(OUTPUTS):
        sys.exit(f"outputs/ papkasi topilmadi: {OUTPUTS}")
    items = []
    for name in os.listdir(OUTPUTS):
        m = PATTERN.match(name)
        if not m:
            continue
        items.append({
            "file": os.path.join(OUTPUTS, name),
            "name": name,
            "ver": int(m.group("ver")),
            "voice": m.group("voice").lower(),
            "text": m.group("text").lower(),
            "model": (m.group("model") or "edge").lower(),
            "tag": (m.group("tag") or "").lower(),
        })
    # A/B: matn -> ovoz -> model -> versiya (1 keyin 2)
    items.sort(key=lambda x: (x["text"], x["voice"], x["model"], x["tag"], x["ver"]))
    return items


def play_file(path):
    if platform.system() == "Windows":
        try:
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME)  # bloklaydi
            return
        except Exception as exc:  # WAV bo'lmasa yoki winsound ishlamasa
            print(f"  winsound ishlamadi ({exc}); os.startfile ishlatiladi")
            os.startfile(path)  # noqa: S606 - Windows'da standart pleyer
            time.sleep(2.0)
    else:
        # Windows bo'lmasa ham skript yiqilmasin (Termux/Android, Linux)
        from shutil import which
        import wave

        if which("termux-media-player"):
            with wave.open(path, "rb") as w:
                seconds = w.getnframes() / float(w.getframerate())
            os.system(f'termux-media-player play "{path}" >/dev/null 2>&1')
            time.sleep(seconds + 0.4)  # MediaPlayer fon rejimida ijro etadi
            return
        for cmd in (["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", path],
                    ["aplay", "-q", path],
                    ["play", "-q", path]):
            if which(cmd[0]):
                os.system(" ".join(f'"{c}"' if " " in c else c for c in cmd))
                return
        print("  (ijro etuvchi topilmadi: ffplay/aplay/play/termux-media-player)")


def main():
    ap = argparse.ArgumentParser(description="Gapiring v1/v2 A/B tinglash")
    ap.add_argument("--voice", choices=["f1", "m1"], help="faqat shu ovoz")
    ap.add_argument("--text", choices=sorted(TEXT_NAMES), help="faqat shu matn")
    ap.add_argument("--model", choices=["edge", "large"], help="faqat shu model")
    ap.add_argument("--no-pause", action="store_true", help="oraliq pauzasiz")
    args = ap.parse_args()

    items = [x for x in collect()
             if (not args.voice or x["voice"] == args.voice)
             and (not args.text or x["text"] == args.text)
             and (not args.model or x["model"] == args.model)]

    if not items:
        sys.exit("Mos fayl topilmadi. Avval sintez skriptini ishga tushiring.")

    pause = 0.0 if args.no_pause else 1.0
    for i, it in enumerate(items):
        label = f"V{it['ver']} {it['voice']} matn {it['text']}"
        if it["model"] != "edge":
            label += f" ({it['model']})"
        if it["tag"]:
            label += f" [{it['tag']}]"
        print(f"[{i + 1}/{len(items)}] {label}  ->  {it['name']}", flush=True)
        play_file(it["file"])
        if pause and i < len(items) - 1:
            time.sleep(pause)
    print("Tayyor.")


if __name__ == "__main__":
    main()
