#!/usr/bin/env python3
"""Glos wariant C (Sidon + lancuch "gleboki" ze studio.py) liczony raz na CALYM nagraniu, zeby kazda wersja montazu
(i kazde przyszle przeciecie) brala ten sam przetworzony dzwiek. 3.12.2026, Jakub przez PBM: "glos glebszy i czystszy,
bez echa, jak kiedys" = Sidon (sarulab-speech/sidon-v0.1, MIT, lokalnie, bez klucza) + EQ glebi + kompresja + de-esser.

Wejscie: ZRODLO.wav (dzwiek calego nagrania, 48 kHz mono) i ZRODLO_sidon.wav (sidon_infer.py na tym samym pliku).
Wyjscie: ZRODLO_c.wav (48 kHz, 24 bit, ta sama os czasu co oryginal, bez loudnorm: robi go aroll.py).
Uzycie: uv run --no-project --with numpy python3 -I glos_c.py ZRODLO.wav [lowshelf_dB] [highshelf5k_dB]
lowshelf: 7,5 dB gdy Sidon odchudza dol o 4-6 dB (nagrania z 13.11), 3,5 dB gdy nie (kamera Sony + krawatowy, 1.12) -
zmierz LTAS oryginalu i Sidona, zanim wybierzesz.
"""
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
DET = "dfrequency=6500:dqfactor=1.5:dftype=bandpass"
DEESS = ("adynamicequalizer=threshold={thr:.6f}:" + DET + ":tfrequency=6500:tqfactor=1.0:tftype=bell:"
         "attack=4:release=2:ratio=0.7:range=9:mode=cutabove")
COMP_DEEP = "acompressor=threshold=-28dB:ratio=4:attack=5:release=120:knee=4:makeup=2"


def read(p):
    with wave.open(str(p)) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw == 2:
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    elif sw == 4:
        x = np.frombuffer(raw, np.int32).astype(np.float32) / 2 ** 31
    else:
        x = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        x = (x[:, 0].astype(np.int32) | (x[:, 1].astype(np.int32) << 8) | (x[:, 2].astype(np.int8).astype(np.int32) << 16)).astype(np.float32) / 2 ** 23
    return sr, x.reshape(-1, ch).mean(axis=1)


def env_ms(x, sr):
    h = sr // 1000
    n = len(x) // h
    return np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(axis=1) + 1e-12)


def lag_ms(a, b, sr, max_ms=150):
    ea, eb = np.log(env_ms(a, sr)), np.log(env_ms(b, sr))
    n = min(len(ea), len(eb))
    ea, eb = ea[:n] - ea[:n].mean(), eb[:n] - eb[:n].mean()
    return max(range(-max_ms, max_ms + 1), key=lambda k: np.dot(ea[max(0, -k):n - max(0, k)], eb[max(0, k):n - max(0, -k)]))


def deess_threshold(eq_wav, td):
    lw = Path(td) / "listen.wav"
    subprocess.run(FF + ["-i", str(eq_wav), "-af", f"adynamicequalizer=mode=listen:{DET}", "-c:a", "pcm_s32le", str(lw)], check=True)
    sr, det = read(lw)
    _, x = read(eq_wav)
    h = sr // 100
    n = min(len(det), len(x)) // h
    fr = x[:n * h].reshape(n, h)
    d_db = 20 * np.log10(np.abs(det[:n * h]).reshape(n, h).mean(axis=1) + 1e-9)
    S = np.abs(np.fft.rfft(fr * np.hanning(h), axis=1)) ** 2
    f = np.fft.rfftfreq(h, 1 / sr)
    e_hi, e_mid = S[:, (f >= 4500) & (f < 9000)].sum(axis=1), S[:, (f >= 300) & (f < 2000)].sum(axis=1)
    lvl = 10 * np.log10(S.sum(axis=1) + 1e-12)
    speech = lvl > lvl.max() - 35
    sib, vow = speech & (e_hi > e_mid), speech & (e_mid > 10 * e_hi)
    thr_db = max(float(np.percentile(d_db[vow], 98)), float(np.percentile(d_db[sib], 40)))
    print(f"de-esser: prog {thr_db:.1f} dB (sybilanty {sib.sum()}, samogloski {vow.sum()})")
    return 10 ** (thr_db / 20)


def main():
    global D
    arg = Path(sys.argv[1])
    if arg.suffix == ".wav":
        D, name = arg.resolve().parent, arg.stem
    else:
        name = sys.argv[1]
    low = float(sys.argv[2]) if len(sys.argv) > 2 else 7.5
    hi5 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    sr, x = read(D / f"{name}.wav")
    sr2, y = read(D / f"{name}_sidon.wav")
    assert sr == sr2 == 48000
    lag = lag_ms(x, y, sr)
    k = lag * sr // 1000
    if k > 0:
        y = np.concatenate([y[k:], np.zeros(k, np.float32)])
    elif k < 0:
        y = np.concatenate([np.zeros(-k, np.float32), y[:k]])
    y = y[:len(x)] if len(y) >= len(x) else np.concatenate([y, np.zeros(len(x) - len(y), np.float32)])
    print(f"{name}: przesuniecie Sidona {lag:+d} ms, po wyrownaniu {lag_ms(x, y, sr):+d} ms")
    deep = (f"highpass=f=55,lowshelf=f=170:t=s:w=0.7:g={low},equalizer=f=400:t=q:w=1.2:g=-2,"
            + (f"highshelf=f=5000:t=s:w=0.6:g={hi5}," if hi5 else "") + "highshelf=f=10000:t=s:w=0.7:g=1.5")
    with tempfile.TemporaryDirectory() as td:
        al = Path(td) / "al.wav"
        with wave.open(str(al), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        eq = Path(td) / "eq.wav"
        subprocess.run(FF + ["-i", str(al), "-af", deep + "," + COMP_DEEP, "-c:a", "pcm_s32le", str(eq)], check=True)
        thr = deess_threshold(eq, td)
        out = D / f"{name}_c.wav"
        subprocess.run(FF + ["-i", str(eq), "-af", DEESS.format(thr=thr) + ",volume=-3dB", "-c:a", "pcm_s24le", str(out)], check=True)
    print(f"-> {out}")


if __name__ == "__main__":
    main()
