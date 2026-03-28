#!/usr/bin/env python3
"""
PDF Signature Stamper
Stamps handwritten signature images + name/title/date onto PDF signature pages.
Uses handwriting font (Caveat) for natural look with dark blue ballpoint ink color.
"""

import os
import sys
import glob
import random
import argparse
from PIL import Image
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO

# ---------- Configuration ----------

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(SCRIPT_DIR, "assets", "fonts", "Caveat.ttf")
SIGNATURES_DIR = os.path.join(SCRIPT_DIR, "assets", "signatures")

# Dark blue ballpoint pen color
INK_COLOR = (0.102, 0.227, 0.420)  # #1a3a6b

# Base signature size in PDF points
BASE_SIG_W = 55
BASE_SIG_H = 55

# Size variations (~10%) for natural look
VARIATIONS = [
    (1.00, 1.00),
    (1.08, 0.95),
    (0.92, 1.05),
    (1.05, 0.93),
    (0.94, 1.07),
]


def make_transparent(img_path):
    """Remove white/near-white background from signature image."""
    img = Image.open(img_path).convert("RGBA")
    data = list(img.getdata())
    new_data = [
        (255, 255, 255, 0) if (r > 220 and g > 220 and b > 220) else (r, g, b, a)
        for r, g, b, a in data
    ]
    img.putdata(new_data)
    return img


def load_signatures():
    """Load and prepare transparent signature images."""
    patterns = ["*.png", "*.jpg", "*.jpeg"]
    sig_files = []
    for pat in patterns:
        sig_files.extend(glob.glob(os.path.join(SIGNATURES_DIR, pat)))

    if not sig_files:
        print(f"ERROR: No signature images found in {SIGNATURES_DIR}")
        print("Please place your signature PNG/JPG files in the assets/signatures/ directory.")
        sys.exit(1)

    sig_files.sort()
    transparent_sigs = []
    for sf in sig_files:
        img = make_transparent(sf)
        # Save to temp
        tmp_path = os.path.join(SIGNATURES_DIR, f".transparent_{os.path.basename(sf)}")
        img.save(tmp_path)
        transparent_sigs.append(tmp_path)
        print(f"  Loaded signature: {os.path.basename(sf)} ({img.size[0]}x{img.size[1]})")

    return transparent_sigs


def stamp_pdf(
    pdf_path,
    output_path,
    sig_file,
    name="Leonard Chow Yi Ding",
    title=None,
    date_str=None,
    sig_pos=(325, 637),
    name_pos=(345, 633),
    title_pos=None,
    date_pos=None,
    variation=(1.0, 1.0),
):
    """Stamp signature, name, title and date onto a PDF page."""
    reader = PdfReader(pdf_path)
    page = reader.pages[0]
    page_w = float(page.mediabox.width)
    page_h = float(page.mediabox.height)

    w_scale, h_scale = variation
    sig_w = BASE_SIG_W * w_scale
    sig_h = BASE_SIG_H * h_scale

    # Random micro-offsets for natural look
    def jitter(pos, amount=2):
        return (pos[0] + random.uniform(-amount, amount),
                pos[1] + random.uniform(-amount, amount))

    overlay_buf = BytesIO()
    c = rl_canvas.Canvas(overlay_buf, pagesize=(page_w, page_h))
    ink_r, ink_g, ink_b = INK_COLOR

    # 1. Signature image
    sx, sy = jitter(sig_pos)
    sig_reader = ImageReader(sig_file)
    c.drawImage(sig_reader, sx, sy, width=sig_w, height=sig_h, mask='auto')

    # 2. Name
    if name and name_pos:
        c.setFont('Caveat', 13 + random.uniform(-0.5, 0.5))
        c.setFillColorRGB(ink_r, ink_g, ink_b)
        nx, ny = jitter(name_pos, 1)
        c.saveState()
        c.translate(nx, ny)
        c.rotate(random.uniform(-1.5, 1.5))
        c.drawString(0, 0, name)
        c.restoreState()

    # 3. Title
    if title and title_pos:
        c.setFont('Caveat', 13 + random.uniform(-0.5, 0.5))
        c.setFillColorRGB(ink_r, ink_g, ink_b)
        tx, ty = jitter(title_pos, 1)
        c.saveState()
        c.translate(tx, ty)
        c.rotate(random.uniform(-1.5, 1.5))
        c.drawString(0, 0, title)
        c.restoreState()

    # 4. Date
    if date_str and date_pos:
        c.setFont('Caveat', 12 + random.uniform(-0.5, 0.5))
        c.setFillColorRGB(ink_r, ink_g, ink_b)
        dx, dy = jitter(date_pos, 1)
        c.saveState()
        c.translate(dx, dy)
        c.rotate(random.uniform(-1.0, 1.0))
        c.drawString(0, 0, date_str)
        c.restoreState()

    c.save()

    overlay_buf.seek(0)
    overlay_reader = PdfReader(overlay_buf)
    page.merge_page(overlay_reader.pages[0])

    writer = PdfWriter()
    writer.add_page(page)
    with open(output_path, "wb") as f:
        writer.write(f)


def main():
    parser = argparse.ArgumentParser(description="Stamp signature onto PDF documents")
    parser.add_argument("pdfs", nargs="+", help="PDF files to sign")
    parser.add_argument("--name", default="Leonard Chow Yi Ding", help="Signer name")
    parser.add_argument("--title", default=None, help="Signer title (e.g. Director)")
    parser.add_argument("--date", default=None, help="Date string (e.g. '28 March 2026')")
    parser.add_argument("--output-dir", "-o", default=None, help="Output directory")
    parser.add_argument("--sig-x", type=float, default=325, help="Signature X position (pt)")
    parser.add_argument("--sig-y", type=float, default=637, help="Signature Y position (pt)")
    parser.add_argument("--name-x", type=float, default=345, help="Name X position (pt)")
    parser.add_argument("--name-y", type=float, default=633, help="Name Y position (pt)")
    args = parser.parse_args()

    # Register font
    pdfmetrics.registerFont(TTFont('Caveat', FONT_PATH))

    # Load signatures
    print("Loading signatures...")
    sigs = load_signatures()

    # Date default
    if not args.date:
        from datetime import date
        args.date = date.today().strftime("%-d %B %Y")

    # Output dir
    out_dir = args.output_dir
    if not out_dir:
        out_dir = os.path.dirname(args.pdfs[0]) or "."
        out_dir = os.path.join(out_dir, "signed")
    os.makedirs(out_dir, exist_ok=True)

    # Calculate positions
    title_pos = (args.name_x, args.name_y - 18) if args.title else None
    date_y = (args.name_y - 36) if args.title else (args.name_y - 18)
    date_pos = (args.name_x, date_y)

    # Sign each PDF
    for i, pdf_path in enumerate(args.pdfs):
        variation = VARIATIONS[i % len(VARIATIONS)]
        sig_file = sigs[i % len(sigs)]
        out_path = os.path.join(out_dir, os.path.basename(pdf_path))

        stamp_pdf(
            pdf_path=pdf_path,
            output_path=out_path,
            sig_file=sig_file,
            name=args.name,
            title=args.title,
            date_str=args.date,
            sig_pos=(args.sig_x, args.sig_y),
            name_pos=(args.name_x, args.name_y),
            title_pos=title_pos,
            date_pos=date_pos,
            variation=variation,
        )
        print(f"  Signed: {os.path.basename(pdf_path)}")

    print(f"\nDone! Output: {out_dir}")


if __name__ == "__main__":
    main()
