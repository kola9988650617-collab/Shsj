import json
import os
import wave
import numpy as np
from scipy.signal import butter, filtfilt

SYNC_JSON = "data/sync.json"
OUT_WAV = "audio/sfx_bed.wav"
SR = 44100

def lowpass(sig, cutoff, order=3):
    b, a = butter(order, min(0.99, cutoff / (SR * 0.5)), btype="low")
    return filtfilt(b, a, sig)

def bandpass(sig, lo, hi, order=2):
    b, a = butter(order, [max(0.001, lo / (SR * 0.5)), min(0.99, hi / (SR * 0.5))], btype="band")
    return filtfilt(b, a, sig)

def add_at(buf_l, buf_r, start_sec, sig_l, sig_r=None):
    if sig_r is None:
        sig_r = sig_l
    idx = int(max(0, start_sec) * SR)
    end = min(len(buf_l), idx + len(sig_l))
    if end > idx:
        buf_l[idx:end] += sig_l[:end - idx]
        buf_r[idx:end] += sig_r[:end - idx]

def make_boom(dur=1.4, f_hi=106.0, f_lo=26.0, amp=0.38):
    n = int(dur * SR)
    it = np.arange(n) / SR
    freq = f_lo + (f_hi - f_lo) * np.exp(-it * 8.2)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-it * 2.4) * amp

def make_whoosh(rng, dur=0.5, lo=260, hi=2800, amp=0.14):
    n = int(dur * SR)
    st = np.arange(n) / SR
    return bandpass(rng.standard_normal(n), lo, hi) * (np.sin(np.pi * st / dur) ** 1.5) * amp

def generate(sync_path=SYNC_JSON, out_path=OUT_WAV):
    with open(sync_path, "r", encoding="utf-8") as f:
        sync = json.load(f)

    dur = float(sync["durationSeconds"])
    s = sync["shots"]
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(2029)

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    fade_in = np.minimum(1.0, t / 0.4)
    fade_out = np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.6))

    m_hope = np.clip((s["s11_wrong_iron_mask"] - t) / 0.25, 0, 1)
    m_doom = np.clip((t - s["s11_wrong_iron_mask"]) / 0.25, 0, 1) * np.clip((s["s19_memory_wipe_throne"] - t) / 0.5, 0, 1)
    m_cold = np.clip((t - s["s19_memory_wipe_throne"]) / 0.5, 0, 1)

    pulse = 0.6 + 0.4 * np.sin(2 * np.pi * 2.0 * t)
    p1 = (0.45 * np.sin(2 * np.pi * 130.81 * t) + 0.30 * np.sin(2 * np.pi * 196.0 * t) + 0.22 * np.sin(2 * np.pi * 261.63 * t)) * m_hope * 0.09
    p2 = (0.56 * np.sin(2 * np.pi * 36.71 * t) + 0.32 * np.sin(2 * np.pi * 73.42 * t) + 0.18 * np.sin(2 * np.pi * 87.31 * t)) * (0.68 + 0.32 * pulse) * m_doom * 0.125
    p3 = (0.50 * np.sin(2 * np.pi * 49.0 * t) + 0.30 * np.sin(2 * np.pi * 98.0 * t) + 0.18 * np.sin(2 * np.pi * 116.54 * t)) * m_cold * 0.10

    bed = lowpass((p1 + p2 + p3) * fade_in * fade_out, 560)
    left += bed
    right += np.roll(bed, 195)

    bn = int(0.22 * SR)
    bt = np.arange(bn) / SR
    add_at(left, right, s["s03_quantum_2023"] - 0.35, np.sin(2 * np.pi * 1480 * bt) * np.exp(-bt * 16) * 0.09)
    add_at(left, right, s["s03_quantum_2023"], make_whoosh(rng, 0.55, 380, 4200, 0.16))

    add_at(left, right, s["s04_timeline_flips"] + 0.35, make_boom(0.85, 115, 34, 0.26))
    add_at(left, right, s["s05_sam_stays_falcon"] + 0.2, make_whoosh(rng, 0.45, 220, 1800, 0.13))

    xn = int(0.38 * SR)
    xt = np.arange(xn) / SR
    x_buzz = (np.sin(2 * np.pi * 110 * xt) + 0.6 * np.sin(2 * np.pi * 165 * xt)) * np.exp(-xt * 8.5) * 0.16
    x_boom = make_boom(0.38, 90, 28, 0.25)
    add_at(left, right, s["s06_john_walker_red_x"] + 0.55, x_buzz + x_boom[:len(x_buzz)])

    add_at(left, right, s["s09_loki_1949_dissolve"] + 4.5, make_whoosh(rng, 0.9, 500, 4200, 0.12))
    add_at(left, right, s["s11_wrong_iron_mask"], make_boom(1.5, 130, 24, 0.44))
    add_at(left, right, s["s12_chalkboard_math"] + 1.8, make_whoosh(rng, 0.24, 1800, 6200, 0.12))
    add_at(left, right, s["s14a_machine_explodes"], make_boom(1.7, 135, 24, 0.44))

    exp_n = int(1.4 * SR)
    et = np.arange(exp_n) / SR
    exp_noise = bandpass(rng.standard_normal(exp_n), 90, 2600) * np.exp(-et * 3.4) * 0.24
    add_at(left, right, s["s14a_machine_explodes"], exp_noise, np.roll(exp_noise, 110))

    add_at(left, right, s["s15_castle_doom_storm"] + 0.3, make_boom(1.2, 108, 28, 0.34))
    add_at(left, right, s["s16a_wipes_kangs"] + 0.15, make_whoosh(rng, 0.45, 500, 4400, 0.16))
    add_at(left, right, s["s16c_kills_loki_heart"] + 0.25, make_boom(1.3, 120, 26, 0.38))
    add_at(left, right, s["s17_empty_palm_keycard"] + 0.9, make_whoosh(rng, 0.28, 2400, 7200, 0.10))
    add_at(left, right, s["s18a_616_blindsided"] + 0.1, make_boom(1.6, 86, 24, 0.36))
    add_at(left, right, s["s18b_builds_battleworld"], make_whoosh(rng, 0.6, 350, 3600, 0.14))

    wn = int(1.6 * SR)
    wt = np.arange(wn) / SR
    wipe = (np.sin(2 * np.pi * 659.25 * wt) * 0.4 + np.sin(2 * np.pi * 1318.5 * wt) * 0.28) * np.exp(-wt * 2.5) * 0.10
    add_at(left, right, s["s19_memory_wipe_throne"] + 1.8, wipe, np.roll(wipe, 65))

    sn = int(0.75 * SR)
    st2 = np.arange(sn) / SR
    clang = (np.sin(2 * np.pi * 520 * st2) * 0.4 + np.sin(2 * np.pi * 1040 * st2) * 0.3) * np.exp(-st2 * 8.5) * 0.16
    add_at(left, right, s["s19_memory_wipe_throne"] + 4.4, clang)
    add_at(left, right, s["s20_split_screen_finale"], make_boom(1.4, 112, 26, 0.34))

    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo))
    if peak > 0.72:
        stereo = stereo * (0.72 / peak)
    pcm = (np.tanh(stereo * 1.05) * 32767 * 0.78).astype(np.int16)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"Generated {out_path}: {dur:.2f}s stereo ({os.path.getsize(out_path):,} bytes)")

if __name__ == "__main__":
    generate()
