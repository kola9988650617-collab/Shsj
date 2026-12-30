import glob
import os
from PIL import Image, ImageDraw

OUT_DIR = "qa_frames"
SHEET_PATH = "out/qa-contact-sheet.png"

def main():
    files = sorted(glob.glob(os.path.join(OUT_DIR, "f_*.png")))
    if not files:
        raise RuntimeError(f"No QA PNGs found in {OUT_DIR}")

    cell_w, cell_h = 360, 640
    pad = 14
    header = 28
    cols = 4
    rows = (len(files) + cols - 1) // cols

    sheet = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + header + pad) + pad), (10, 14, 18))
    draw = ImageDraw.Draw(sheet)

    for idx, fp in enumerate(files):
        im = Image.open(fp).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        r, c = idx // cols, idx % cols
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + header + pad)
        lbl = os.path.basename(fp).replace(".png", "").upper()
        draw.text((x + 6, y + 6), lbl, fill=(220, 236, 245))
        sheet.paste(im, (x, y + header))

    os.makedirs(os.path.dirname(SHEET_PATH), exist_ok=True)
    sheet.save(SHEET_PATH, "PNG")
    print(f"Saved QA contact sheet: {SHEET_PATH} ({len(files)} frames)")

if __name__ == "__main__":
    main()
