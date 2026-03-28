# PDF Signer

Stamp handwritten signatures onto PDF documents with natural variation.

## Features

- Overlays signature images onto PDF signature lines
- Adds handwritten name, title, and date using [Caveat](https://fonts.google.com/specimen/Caveat) font
- Dark blue ballpoint pen ink color (#1a3a6b)
- Natural variation: rotates through multiple signature images with ~10% size variation and micro-jitter
- Also available as a [Claude Code](https://claude.ai/claude-code) skill (`/sign`)

## Setup

```bash
pip install -r requirements.txt
```

Place your signature image(s) (PNG/JPG, white background) in `assets/signatures/`.

## Usage

### CLI

```bash
python sign_pdf.py document.pdf --name "Your Name" --title "Director" --date "28 March 2026"
```

Options:
- `--name` — signer name (default: "Leonard Chow Yi Ding")
- `--title` — signer title/position
- `--date` — date string (defaults to today)
- `--output-dir` / `-o` — output directory (default: `signed/` next to input)
- `--sig-x`, `--sig-y` — signature position in PDF points (origin: bottom-left)
- `--name-x`, `--name-y` — name text position

### Claude Code Skill

Copy `skill/sign.md` and `assets/` to `~/.claude/skills/sign/`, then invoke with `/sign` in Claude Code.

## Project Structure

```
pdf-signer/
├── sign_pdf.py              # Main script
├── requirements.txt
├── assets/
│   ├── fonts/
│   │   └── Caveat.ttf       # Handwriting font (OFL license)
│   └── signatures/
│       └── .gitkeep          # Place your signature PNGs here (gitignored)
└── skill/
    └── sign.md               # Claude Code skill definition
```

## License

MIT. Caveat font is licensed under the [SIL Open Font License](https://scripts.sil.org/OFL).
