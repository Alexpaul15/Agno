# Financial Multi-Agent Analysis System

A comprehensive financial analysis system using AI agents to process financial data, evaluate risks, and generate strategic recommendations. Features both command-line and web interfaces.

## Features

- **Multi-Format Support**: CSV, Excel, PDF, Word documents
- **Three Specialized Agents**:
  - Data Analysis Agent: Metrics, trends, visualizations
  - Risk Evaluation Agent: Risk assessment and flags
  - Market Strategy Agent: Strategic recommendations
- **Web Interface**: Streamlit app for easy file upload and analysis
- **Open Source**: Uses local models - no API keys required (test mode)
- **PDF Reports**: Professional reports with insights and visualizations

## Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Run Web Interface (Recommended)

```bash
python -m streamlit run app.py
```

Then open `http://localhost:8501` in your browser.

### Run Command Line

```bash
# Basic usage
python main.py data/your_file.csv

# With custom output name
python main.py data/your_file.csv -o my_report.pdf

# Enhanced workflow
python main.py data/your_file.csv -e
```

## Project Structure

```
agno/
├── agents/              # AI agents (DAA, REA, MSA)
├── config/              # Configuration settings
├── data/                # Input data files
├── data_processor/      # Data ingestion module
├── models/              # LLM model wrappers
├── reports/             # Generated PDF reports
├── output/              # Visualizations and outputs
├── app.py               # Streamlit web interface
├── main.py              # Command-line entry point
└── requirements.txt     # Dependencies
```

## Configuration

### Test Mode (Default - No Downloads)

The system uses test mode by default - no model downloads or API keys needed!

### Use Real Model (Optional)

Create a `.env` file:

```env
# Small model (~600MB)
LOCAL_MODEL_NAME=TinyLlama/TinyLlama-1.1B-Chat-v1.0

# Or medium model (~2.3GB)
LOCAL_MODEL_NAME=microsoft/Phi-3-mini-4k-instruct
```

## Supported File Formats

- **CSV** (`.csv`)
- **Excel** (`.xlsx`, `.xls`)
- **PDF** (`.pdf`)
- **Word** (`.docx`)

## Testing

```bash
# Test the full system
python test_full_system.py
```

## Usage Examples

### Web Interface

1. Run: `python -m streamlit run app.py`
2. Upload your financial data file
3. Click "Run Analysis"
4. View results and download PDF report

### Command Line

```bash
# Process a CSV file
python main.py data/financials.csv

# Enhanced mode with inter-agent communication
python main.py data/financials.xlsx -e

# Custom report name
python main.py data/financials.pdf -o quarterly_report.pdf
```

### Programmatic Usage

```python
from main import FinancialMultiAgentSystem

system = FinancialMultiAgentSystem()
results = system.process_financial_data("data/financials.csv")

print(f"Risk Level: {results['risk_results']['overall_risk_level']}")
print(f"Report: {results['report_path']}")
```

## Troubleshooting

### Memory Issues
- System uses test mode by default (no PyTorch needed)
- For real models, use smaller models or enable quantization

### Port Already in Use
```bash
python -m streamlit run app.py --server.port 8502
```

### Import Errors
```bash
pip install -r requirements.txt
```

## Output

- **PDF Reports**: `reports/financial_report_*.pdf`
- **Visualizations**: `output/visualizations/`
- **Logs**: Console output

## Development

### Adding New Features

- **New Agents**: Add to `agents/` directory
- **New Formats**: Extend `data_processor/data_ingestion.py`
- **Custom Reports**: Modify `reports/pdf_generator.py`

## Dependencies

See `requirements.txt` for full list. Key dependencies:
- `agno` - Multi-agent framework
- `streamlit` - Web interface
- `transformers` - Local LLM support (optional)
- `pandas` - Data processing
- `reportlab` - PDF generation

## Contributing

Contributions welcome! Please ensure tests pass before submitting.

## License

[Add your license here]

---

**Built with Agno Multi-Agent Framework | Open Source | No API Keys Required**
