# 🏥 Reinsurance Claims AI Processing System

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-red.svg)](https://streamlit.io)
[![OpenRouter](https://img.shields.io/badge/AI-OpenRouter-green.svg)](https://openrouter.ai)

A comprehensive, AI-powered insurance claims processing system that leverages OpenRouter's Grok-4-Fast model for intelligent document analysis, validation, and decision-making with complete transparency.

## Features

- **Document Ingestion**: PDF, CSV, XLSX, JSON, TXT, DOCX support
- **Claim Harmonization**: Unified data schema from multiple sources  
- **Deduplication**: Rule-based and AI-powered duplicate detection
- **Validation**: Hybrid deterministic + AI validation engine
- **Supervisor Review**: Interactive console for manual review
- **Outputs**: JSON decisions, text reports, email drafts, audit logs
- **Dashboard**: Streamlit web interface

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Launch dashboard
python -m streamlit run src/dashboard.py

# Command line processing
python src/main.py --input /path/to/documents --output /path/to/results
```

## Usage

### Web Dashboard
1. Open http://localhost:8502
2. Upload claim documents
3. Review processing results
4. Download generated outputs

### Command Line
- `--input`: Input directory containing documents
- `--output`: Output directory for results (default: output/)
- `--skip-supervisor`: Auto-approve supervisor reviews
- `--dashboard`: Launch web interface

## Architecture

```
Documents → Ingest → Harmonize → Dedupe → Validate → Supervisor → Output
```

1. **Ingest**: Extract and classify documents
2. **Harmonize**: Create unified claim records
3. **Dedupe**: Remove duplicate claims
4. **Validate**: Check rules and run AI analysis  
5. **Supervisor**: Manual review if needed
6. **Output**: Generate decisions and reports

## Output Structure

```
output/
├── json/       # Machine-readable decisions
├── reports/    # Human-readable text reports  
├── emails/     # Draft communications
└── audit/      # Processing audit trails
```

## Configuration

Set `GOOGLE_API_KEY` environment variable for AI validation features.

## Requirements

- Python 3.8+
- Streamlit
- pandas
- requests
- python-dateutil