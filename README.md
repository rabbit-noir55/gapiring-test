# Gapiring v1 vs v2 — ovoz sinovi

Uch matn, ikki ovoz (`f1` ayol, `m1` erkak), ikki versiya. `edge` modeli hammasi uchun,
`large` faqat `a` matni uchun (muvaffaqiyatli bo'lsa).

## Nima ishlatiladi (PyPI'dan tekshirilgan)

| | V1 | V2 |
|---|---|---|
| pip | `gapiring<0.2` → **0.1.7** | `gapiring` → **0.2.0** |
| Model repo | `islomov/gapi-uz-gapiring-v1` | `islomov/gapi-uz-gapiring-v2` |
| Ingliz so'zlar | `dictionary=True` (Payme → Peymi) | kerak emas, model o'zi o'qiydi |
| CLI | `gapiring say TEXT --out f.wav --model edge --voice f1 --dictionary` | `gapiring say TEXT --out f.wav --model edge --voice f1` |
| Python | `Gapiring("edge", dictionary=True)` | `Gapiring("edge")` |

Model birinchi ishga tushishda Hugging Face'dan yuklanadi (edge ~117 MB, large ~346 MB int8).

## Fayllar

- `synth.py` — bitta versiya/model uchun sintez, `results.jsonl`ga vaqt va hajm yozadi
- `play.py` — A/B tinglash: v1 → v2, bir xil matn va ovoz, orada 1 s pauza (Windows: `winsound`)
- `setup.ps1` — Windows'da ikki venv yaratib, hammasini sintez qiladi
- `.github/workflows/synth.yml` — GitHub Actions'da xuddi shu ish (Linux, haqiqiy wheel'lar)

## Natija fayllari

```
outputs/v1_f1_a.wav ... v1_m1_c.wav      # edge
outputs/v1_f1_a_large.wav ...            # large (faqat a)
outputs/v2_f1_a.wav ... v2_m1_c.wav
outputs/v2_f1_a_large.wav ...
outputs/ab_all.mp3                       # hammasi ketma-ket, 1 s pauza bilan
```

## Windows'da

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
python play.py            # hammasi
python play.py --voice f1 --text a
```

## CI'da

Actions → `gapiring-v1-v2` → Run workflow. Artifact: `gapiring-outputs`.
