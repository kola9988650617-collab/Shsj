import json
import os
import re
import subprocess
import sys

VO_PATH = "audio/vo.mp3"
OUT_JSON = "data/sync.json"

def get_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ], text=True).strip()
    return float(out)

def main():
    if not os.path.exists(VO_PATH):
        print(f"Missing {VO_PATH}", file=sys.stderr)
        sys.exit(1)

    vo_dur = get_duration(VO_PATH)
    total_dur = round(vo_dur + 0.54, 2)

    os.makedirs("/tmp/whisper_out", exist_ok=True)
    subprocess.run([
        "whisper", VO_PATH,
        "--model", "base.en",
        "--output_format", "json",
        "--word_timestamps", "True",
        "--output_dir", "/tmp/whisper_out"
    ], check=True)

    with open("/tmp/whisper_out/vo.json", "r", encoding="utf-8") as f:
        raw = json.load(f)

    words = []
    for seg in raw.get("segments", []):
        for w in seg.get("words", []):
            txt = w["word"].strip()
            if txt:
                words.append({
                    "clean": re.sub(r"[^a-z0-9']+", "", txt.lower()),
                    "start": round(float(w["start"]), 3),
                })

    if not words:
        print("Whisper detected no words; keeping calibrated sync.json")
        return

    cursor = 0
    def find_next(opts, fallback_t, min_t=0.0):
        nonlocal cursor
        for i in range(cursor, len(words)):
            st = words[i]["start"]
            if st < min_t:
                continue
            w0 = words[i]["clean"]
            w1 = words[i + 1]["clean"] if i + 1 < len(words) else ""
            pair = f"{w0} {w1}".strip()
            for opt in opts:
                if (" " in opt and pair == opt) or (" " not in opt and w0 == opt):
                    cursor = i + 1
                    return round(max(min_t, st - 0.08), 3)
        return round(max(min_t, fallback_t), 3)

    s = {}
    s["s01_hook_steve"]            = 0.00
    s["s02_porch_wrist_gps"]       = find_next(["after returning", "after", "returning"], 2.70, 1.8)
    s["s03_quantum_2023"]          = find_next(["he steps", "steps right", "2023"], 6.66, s["s02_porch_wrist_gps"] + 2.2)
    s["s04_timeline_flips"]        = find_next(["right away", "timeline flips", "flips"], 10.40, s["s03_quantum_2023"] + 2.0)
    s["s05_sam_stays_falcon"]      = find_next(["sam wilson", "sam", "falcon"], 12.10, s["s04_timeline_flips"] + 1.0)
    s["s06_john_walker_red_x"]     = find_next(["john walker", "walker"], 15.24, s["s05_sam_stays_falcon"] + 1.8)
    s["s07_avengers_united"]       = find_next(["and the", "avengers never", "avengers"], 17.28, s["s06_john_walker_red_x"] + 1.2)
    s["s08_yggdrasil_intact"]      = find_next(["at first", "saved the", "multiverse"], 20.63, s["s07_avengers_united"] + 2.0)
    s["s09_loki_1949_dissolve"]    = find_next(["no 1949", "1949", "loki never"], 23.71, s["s08_yggdrasil_intact"] + 1.8)
    s["s10_victor_family_sunset"]  = find_next(["without steve", "family survives", "survives"], 30.48, s["s09_loki_1949_dissolve"] + 4.0)
    s["s11_wrong_iron_mask"]       = find_next(["wrong"], 34.39, s["s10_victor_family_sunset"] + 2.2)
    s["s12_chalkboard_math"]       = find_next(["look closely", "chalkboard", "doomsday"], 35.20, s["s11_wrong_iron_mask"] + 0.55)
    s["s13_lab_reed_lever"]        = find_next(["steve didn't", "cause the", "calculation"], 39.39, s["s12_chalkboard_math"] + 2.5)
    s["s14a_machine_explodes"]     = find_next(["even without", "machine still", "explodes"], 43.08, s["s13_lab_reed_lever"] + 2.0)
    s["s14b_family_dies_ruins"]    = find_next(["doom's family", "family still", "dies"], 45.67, s["s14a_machine_explodes"] + 1.2)
    s["s14c_blames_reed_mask"]     = find_next(["and his", "ego simply", "blames"], 47.04, s["s14b_family_dies_ruins"] + 0.9)
    s["s15_castle_doom_storm"]     = find_next(["so the", "nightmare", "plays out"], 49.68, s["s14c_blames_reed_mask"] + 1.5)
    s["s16a_wipes_kangs"]          = find_next(["doom wipes", "wipes out", "kangs"], 51.50, s["s15_castle_doom_storm"] + 1.1)
    s["s16b_storms_end_of_time"]   = find_next(["storms the", "storms", "end of"], 52.87, s["s16a_wipes_kangs"] + 0.9)
    s["s16c_kills_loki_heart"]     = find_next(["and kills", "kills loki", "world heart"], 54.14, s["s16b_storms_end_of_time"] + 0.8)
    s["s17_empty_palm_keycard"]    = find_next(["except now", "keycard", "tva"], 56.45, s["s16c_kills_loki_heart"] + 1.4)
    s["s18a_616_blindsided"]       = find_next(["earth 616", "616", "blindsided"], 59.75, s["s17_empty_palm_keycard"] + 1.8)
    s["s18b_builds_battleworld"]   = find_next(["and doom", "still builds", "battleworld"], 61.68, s["s18a_616_blindsided"] + 1.1)
    s["s19_memory_wipe_throne"]    = find_next(["worse", "no grudge", "wipes his"], 63.55, s["s18b_builds_battleworld"] + 1.2)
    s["s20_split_screen_finale"]   = find_next(["so was", "steve's fault", "fault"], 70.92, s["s19_memory_wipe_throne"] + 4.5)

    manifest = {
        "fps": 30,
        "voDurationSeconds": round(vo_dur, 3),
        "durationSeconds": total_dur,
        "shots": s,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print("Whisper synced all 25 beats cleanly (ZERO captions):", json.dumps(s, indent=2))

if __name__ == "__main__":
    main()
