# DocMind — Local On-Device Document AI Assistant

**DocMind** is a 100% offline, privacy-first Document Question-Answering assistant. Upload any text-based PDF, ask questions in plain English, and receive grounded answers with **exact page-level citations** and retrieved source passages—running completely on a standard laptop with **no cloud APIs, no internet connection, and no GPU**.

Built and benchmarked on constrained hardware (**Intel Celeron N4020, 4 GB RAM, Windows 10**) using a quantized 0.5B local LLM (`Qwen2.5-0.5B-Instruct`) and lightweight BM25 keyword retrieval.

---

## Features

- **100% On-Device & Private:** Zero data leaves your laptop. Suitable for confidential university, legal, and enterprise documents.
- **Exact Page Citations:** Every answer cites the exact page numbers and displays the retrieved source passages side-by-side.
- **Honest Abstention:** When the document does not contain enough evidence, DocMind abstains (*"The provided document does not contain enough information to answer this question."*) instead of fabricating an answer.
- **Ultra-Lightweight:** Uses `rank-bm25` and `llama.cpp` instead of PyTorch or heavy vector databases, keeping Python RAM usage under 40 MB.
- **Built-in Benchmarking & Research:** Includes an automated 25-question evaluation pipeline (`app/evaluator.py`) and a weighted scoring generator for 25 Indian private universities (`research/build_university_sheet.py`).

---

## Architecture

```text
PDF Upload (e.g., 157-page AICTE AI & DS Model Curriculum)
   ↓
PyMuPDF (Page-preserving text extraction)
   ↓
Overlapping Text Chunking (600 chars, 100-char overlap)
   ↓
BM25 Keyword Retrieval (rank-bm25)
   ↓
Compact Top-K Passages → Local llama.cpp Server (Qwen2.5-0.5B-Instruct Q4_0)
   ↓
Grounded Answer + Source Page Numbers + Latency & RAM Telemetry
```

---

## Prerequisites

Before you start, make sure you have:

1. **Python 3.10 or higher** installed and added to your system PATH.
2. **Git** installed (or download this repository as a ZIP).
3. **`llama.cpp` (`llama-server`)** installed and accessible from your terminal:
   - **Windows:**
     1. Go to the [llama.cpp Releases](https://github.com/ggerganov/llama.cpp/releases) page.
     2. Download the prebuilt Windows CPU archive (e.g., `llama-...-bin-win-avx2-x64.zip`, or `noavx` for older CPUs like Intel Celeron).
     3. Extract the ZIP folder (e.g., to `C:\llama-cpp`) and add that folder to your Windows **System PATH** environment variable.
     4. Verify installation in a new terminal:
        ```cmd
        llama-server --version
        ```
   - **macOS:**
     ```bash
     brew install llama.cpp
     ```
   - **Linux:** Build from source or download the Linux binary from the [llama.cpp Releases](https://github.com/ggerganov/llama.cpp/releases) page.

---

## Step-by-Step Setup & Deployment (Under 10 Minutes)

### Step 1: Clone the Repository

```cmd
git clone https://github.com/Enbi31/DocMind.git
cd AI-assignment
```

### Step 2: Create a Virtual Environment & Install Dependencies

**Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate
pip install --no-cache-dir -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install --no-cache-dir -r requirements.txt
```

### Step 3: Download the Local LLM (~429 MB)

1. Create a `models` folder in the project root if it does not already exist:
   ```cmd
   mkdir models
   ```
2. Download **`qwen2.5-0.5b-instruct-q4_0.gguf`** from Hugging Face:
   - Repository: [Qwen/Qwen2.5-0.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF)
3. Place the downloaded file at:
   ```text
   models/qwen2.5-0.5b-instruct-q4_0.gguf
   ```

### Step 4: Add a PDF Document (Optional Auto-Load)

1. Create a `data` folder in the project root if it does not already exist:
   ```cmd
   mkdir data
   ```
2. Place any text-based PDF (40+ pages recommended; tested with the 157-page **AICTE Model Curriculum for UG Degree Course in CSE – AI & Data Science**) at:
   ```text
   data/curriculum.pdf
   ```
*(Note: You can also skip this step and upload any PDF directly through the DocMind web interface after starting the app.)*

### Step 5: Start the Local LLM Server (Terminal 1)

Open **Terminal 1** in the project root and start `llama-server`. **Keep this terminal open while using DocMind.**

**Windows (CMD):**
```cmd
llama-server -m "models\qwen2.5-0.5b-instruct-q4_0.gguf" -c 1024 -t 2 -ngl 0 --parallel 1 --host 127.0.0.1 --port 8080
```

**macOS / Linux:**
```bash
llama-server -m "models/qwen2.5-0.5b-instruct-q4_0.gguf" -c 1024 -t 2 -ngl 0 --parallel 1 --host 127.0.0.1 --port 8080
```

*(Tip: If your laptop has 4 or more CPU cores, you can increase `-t 2` to `-t 4` for faster responses.)*

Wait until you see:
```text
server_on_li: listening on http://localhost:8080
```

### Step 6: Start the DocMind Web App (Terminal 2)

Open a **second terminal**, activate your virtual environment, and launch FastAPI:

**Windows (CMD):**
```cmd
venv\Scripts\activate
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

**macOS / Linux:**
```bash
source venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

### Step 7: Open DocMind in Your Browser

- **Web Interface:** `http://127.0.0.1:8001`
- **Interactive API Docs (Swagger):** `http://127.0.0.1:8001/docs`

---

## How to Use DocMind

### Web Interface
1. **Upload or Check PDF:** If `data/curriculum.pdf` is present, it is indexed automatically on startup. To use another document, click **Upload PDF** and select any text-based `.pdf` file.
2. **Ask a Question:** Enter a specific question in the chat bar and press Enter.
3. **Verify Sources:** DocMind returns a grounded answer with page badges (e.g., `Page 49`, `Page 92`) and displays the exact retrieved passages with BM25 relevance scores on the right panel.
4. **Unanswerable Questions:** Asking about information not in the PDF (e.g., *"What is the annual tuition fee?"*) triggers an honest abstention message with no fabricated citations.

### REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the DocMind web UI |
| `GET` | `/health` | Returns service health status |
| `GET` | `/status` | Returns indexed PDF name, page count, chunk count, and RAM usage |
| `POST` | `/upload` | Uploads and indexes a new PDF (`multipart/form-data`) |
| `POST` | `/ask` | Answers a question (`{"question": "...", "top_k": 3}`) |

---

## Running the 25-Question Evaluation Benchmark

With **Terminal 1 (`llama-server`)** still running, stop Uvicorn in Terminal 2 (`Ctrl + C`) and run:

```cmd
python -m app.evaluator
```

This runs all 25 test questions (**10 easy, 10 difficult, 5 unanswerable**) defined in `evaluation/questions.json` twice—comparing `top_k=3` (Baseline) against `top_k=2` (Experiment)—and generates:
- `evaluation/evaluation_results.csv`
- `evaluation/evaluation_report.xlsx`

### Observed Benchmark Results (Intel Celeron N4020, 4 GB RAM)

| Metric | Baseline (`top_k = 3`) | Experiment (`top_k = 2`) | Change |
| :--- | :---: | :---: | :---: |
| **Accuracy** | **80.0%** | 72.0% | -8.0% |
| **Avg. Response Time** | 51.23 s | **20.97 s** | **~59% faster** |
| **Avg. Python RAM** | 39.58 MB | **19.94 MB** | **~50% lower** |
| **Hallucination Rate** | **20.0%** | 24.0% | +4.0% |

**Key Takeaway:** Reducing `top_k` from 3 to 2 cut average response time by more than half (51.23 s → 20.97 s) on a 2-core Celeron CPU, while accuracy dropped by 8% because the relevant passage occasionally ranked 3rd in BM25.

### Top 3 Worst Failures & Proposed Fixes
1. **Keyword Mismatch on Paraphrased Questions (BM25 Limitation):**
   - *Cause:* BM25 relies on exact lexical overlap and can miss synonyms or conceptual phrasing.
   - *Fix:* Add lightweight query expansion or hybrid retrieval (BM25 + quantized MiniLM embeddings on 8 GB+ RAM devices).
2. **Multi-Hop Synthesis Questions (0.5B Model Capacity):**
   - *Cause:* A quantized 0.5B model struggles to combine details spread across multiple passages.
   - *Fix:* Upgrade to a 1.5B–3B local model (e.g., `Qwen2.5-3B-Instruct`) on standard 8–16 GB enterprise hardware.
3. **Structured Tables Split Across Chunks:**
   - *Cause:* Fixed 600-character chunking splits credit/syllabus tables, detaching rows from column headers.
   - *Fix:* Use PyMuPDF's `find_tables()` to extract and preserve tables as intact Markdown blocks during indexing.

---

## Reproducing the University Scoring Research

To regenerate the weighted scoring workbook for 25 Indian private universities:

```cmd
python research\build_university_sheet.py
```

Outputs:
- `research/university_data.csv`
- `research/university_scoring.xlsx` (3 tabs: **25 Private Universities**, **Scoring Methodology**, and **Top 5 Analysis**)

**Weighted Criteria:** AI/ML Programs (25%), Digital Infrastructure (20%), Industry Partnerships (20%), Research & Innovation (20%), Scale & Campus Readiness (15%).

---

## Troubleshooting

- **`Could not connect to local llama-server at http://127.0.0.1:8080`:** Make sure Terminal 1 (`llama-server`) is running before asking questions.
- **`[WinError 10048]` (Port already in use):** Change `--port 8001` to another free port such as `--port 8002`.
- **Slow responses on low-end CPUs:** Reduce `top_k` from `3` to `2` or close heavy background browser tabs.
- **`No extractable text found in the PDF`:** DocMind requires text-based PDFs. Image-only scanned PDFs require OCR, which is omitted to keep the footprint lightweight.

---

## Project Structure

```text
AI-assignment/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI server & API routes
│   ├── pdf_processor.py     # PyMuPDF extraction & overlapping chunking
│   ├── retriever.py         # BM25 keyword retriever
│   ├── llm_client.py        # Local llama.cpp HTTP client
│   ├── qa_service.py        # Retrieval + generation + latency/RAM tracking
│   ├── evaluator.py         # Automated 25-question benchmark & Excel export
│   └── templates/
│       └── index.html       # DocMind web UI
├── data/                    # Place curriculum.pdf here (git-ignored)
├── models/                  # Place .gguf model here (git-ignored)
├── evaluation/
│   ├── questions.json
│   ├── evaluation_results.csv
│   └── evaluation_report.xlsx
├── research/
│   ├── build_university_sheet.py
│   ├── university_data.csv
│   └── university_scoring.xlsx
├── requirements.txt
├── .gitignore
└── README.md
```

---

## AI Tools Disclosure

AI coding assistants were used to accelerate boilerplate generation (FastAPI routes, HTML/CSS UI layout, and `openpyxl` formatting) and troubleshoot environment setup. All architecture decisions, hardware trade-offs, local model execution, 25-question benchmarks, and analyses were executed and verified by the author.