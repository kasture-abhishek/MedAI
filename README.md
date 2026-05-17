# MedAI — Rare Disease Prediction & Drug Intelligence System

A RAG-based differential diagnosis system that helps medical professionals identify rare diseases based on symptoms. The system uses TF-IDF cosine similarity to match patient symptoms against a curated database of rare diseases across three medical departments.

## Overview

MedAI is a full-stack web application consisting of:
- **Backend**: FastAPI-based REST API with RAG (Retrieval-Augmented Generation) engine
- **Frontend**: Modern, responsive HTML/CSS/JavaScript interface
- **Database**: Excel-based disease databases for Orthopedics, Gastroenterology, and Gynecology

The system provides:
- Differential diagnosis with confidence scores
- Confirmatory test recommendations
- Drug profiles with adverse drug reactions (ADRs)
- Department-specific disease matching

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. **Navigate to the project directory:**
   ```bash
   cd d:\paid-projects\rare-disease-host\rare-disease-finder
   ```

2. **Install backend dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```

   The required packages include:
   - fastapi==0.111.0
   - uvicorn[standard]==0.29.0
   - openpyxl==3.1.2
   - scikit-learn==1.4.2
   - numpy==1.26.4
   - python-multipart==0.0.9

## Running the Project

1. **Start the FastAPI server:**
   ```bash
   python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The server will:
   - Load disease databases from Excel files
   - Initialize the TF-IDF RAG engine
   - Serve the frontend at `http://localhost:8000`

2. **Access the application:**
   - Open your browser and navigate to: `http://localhost:8000`
   - The API documentation is available at: `http://localhost:8000/docs`

## Project Structure

```
rare-disease-finder/
├── backend/
│   ├── main.py              # FastAPI application and endpoints
│   ├── database.py          # Database loading and management
│   ├── rag_engine.py        # TF-IDF similarity matching engine
│   ├── models.py            # Pydantic models for API
│   └── requirements.txt     # Python dependencies
├── index.html               # Frontend interface
├── RARE_DISEASE_DATABASE.xlsx     # Orthopedics disease database
├── gi diseases reference.xlsx     # Gastroenterology disease database
├── GYNECOLOGY_DATABASE_v2.xlsx    # Gynecology disease database
└── README.md                # This file
```

## API Endpoints

- **GET /** - Serves the frontend (index.html)
- **GET /health** - Health check and database statistics
- **POST /predict** - Run differential diagnosis based on symptoms
  - Request body: `department`, `s1` (primary symptoms), `s2` (secondary symptoms), `s3` (tertiary symptoms), `age`, `gender`
  - Returns: Top 3 disease matches with confidence scores, confirmatory tests, and drug profiles
- **GET /diseases/{dept}** - List all diseases for a specific department

## Supported Departments

- **ortho** - Orthopedics (uses RARE_DISEASE_DATABASE.xlsx)
- **gastro** - Gastroenterology (uses gi diseases reference.xlsx)
- **md** - Gynecology (uses GYNECOLOGY_DATABASE_v2.xlsx)

## How It Works

1. **Database Loading**: On startup, the system loads disease data from Excel files into memory
2. **TF-IDF Indexing**: Symptoms and disease descriptions are indexed using scikit-learn's TF-IDF vectorizer
3. **Symptom Matching**: When a query is submitted, the system:
   - Vectorizes the input symptoms
   - Computes cosine similarity against all diseases in the selected department
   - Returns top 3 matches with confidence scores
4. **Response Generation**: For each match, the system provides:
   - Disease name and category
   - Confidence score
   - Reasoning for the match
   - Recommended confirmatory tests
   - Drug profiles with ADR information

## Development Notes

- The frontend uses vanilla JavaScript with modern CSS (glassmorphism design)
- CORS is enabled to allow local file:// access and localhost connections
- The server automatically reloads on code changes when run with `--reload` flag
- All disease data is sourced from the provided Excel files in the project root

## Troubleshooting

- **Port already in use**: Change the port in the uvicorn command (e.g., `--port 8001`)
- **Missing Excel files**: Ensure all three Excel database files are present in the project root
- **Import errors**: Make sure all dependencies are installed via `pip install -r backend/requirements.txt`

## License

This project is proprietary and confidential.
