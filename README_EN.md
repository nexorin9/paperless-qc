# Paperless-QC - Medical Record Image Quality Control Tool

Medical record image quality control tool, designed for medical records quality control staff to detect image quality issues (missing pages, blurriness, missing fields, etc.) before archiving medical records.

## Core Features

- **Image Preprocessing**: Grayscale/binarization, denoising, skew correction
- **OCR Engine**: PaddleOCR Chinese recognition, PDF multi-page to text, timestamp extraction
- **Timestamp Gap Detection**: Detects missing page probability based on timestamp differences between adjacent pages
- **Image Quality Scoring**: Multi-dimensional weighted scoring (resolution, blur level, skew angle)
- **Rule Engine**: Field validation (admission date ≤ discharge date, etc.)
- **Report Generation**: CSV issue list + HTML visual report

## Tech Stack

- Python 3.10+
- Pillow / OpenCV (image processing)
- PaddleOCR (Chinese OCR)
- FastAPI + Vue3 (web service and frontend)

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### CLI Usage

```bash
python -m src.cli --input data/samples/example.pdf --output result.csv --format csv
```

### Web Service

```bash
cd src/api
uvicorn main:app --reload --port 8000
```

Access http://127.0.0.1:8000 to view the frontend dashboard.

### Run Tests

```bash
pytest tests/ -v
```

## Project Structure

```
paperless-qc/
├── src/
│   ├── preprocessor.py       # Image preprocessing
│   ├── ocr_engine.py         # OCR engine
│   ├── timestamp_detector.py # Timestamp gap detection
│   ├── quality_scorer.py     # Image quality scoring
│   ├── rule_engine.py        # Rule engine
│   ├── reporter.py           # Report generation
│   ├── models.py             # Data models
│   ├── qc_pipeline.py       # QC main pipeline
│   ├── cli.py                # CLI tool
│   └── api/                  # Web API
├── tests/                    # Tests
├── data/                     # Sample data
└── static/                   # Frontend static files
```

## Use Cases

- **Sampling/full inspection before medical record archiving**: Quality control staff use this tool to quickly detect image quality issues before archiving records
- **Self-check before health commission surprise inspections**: Use this tool for self-check before inspections to discover and supplement missing pages
- **Daily medical record quality monitoring**: Continuously monitor medical record image quality and discover systematic issues

## Acceptance Example

Input: Sample PDF (45 pages, pages 12-15 blurry, page 23 missing)
Output: Issue location report within 5 minutes (quality score 62/100, 4 issues)

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
