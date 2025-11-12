"""
Multi-format data ingestion module for financial data.
Supports CSV, Excel (.xlsx), PDF, and DOCX file formats.
"""
import pandas as pd
import fitz  # PyMuPDF
from docx import Document
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging

from config.settings import SUPPORTED_FORMATS

logger = logging.getLogger(__name__)


class DataIngestionError(Exception):
    """Custom exception for data ingestion errors."""
    pass


class FinancialDataIngester:
    """
    Handles ingestion of financial data from multiple file formats.
    Standardizes data into a common pandas DataFrame structure.
    """
    
    def __init__(self):
        self.supported_formats = SUPPORTED_FORMATS
    
    def ingest(self, file_path: str) -> Dict[str, Any]:
        """
        Main ingestion method that routes to appropriate format handler.
        
        Args:
            file_path: Path to the financial data file
            
        Returns:
            Dictionary containing standardized data and metadata
            
        Raises:
            DataIngestionError: If file format is not supported or ingestion fails
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise DataIngestionError(f"File not found: {file_path}")
        
        file_extension = file_path.suffix.lower()
        
        if file_extension not in self.supported_formats:
            raise DataIngestionError(
                f"Unsupported file format: {file_extension}. "
                f"Supported formats: {', '.join(self.supported_formats)}"
            )
        
        logger.info(f"Ingesting file: {file_path} (format: {file_extension})")
        
        try:
            if file_extension == ".csv":
                return self._ingest_csv(file_path)
            elif file_extension in [".xlsx", ".xls"]:
                return self._ingest_excel(file_path)
            elif file_extension == ".pdf":
                return self._ingest_pdf(file_path)
            elif file_extension == ".docx":
                return self._ingest_docx(file_path)
        except Exception as e:
            logger.error(f"Error ingesting file {file_path}: {str(e)}")
            raise DataIngestionError(f"Failed to ingest file: {str(e)}")
    
    def _ingest_csv(self, file_path: Path) -> Dict[str, Any]:
        """Ingest CSV file."""
        try:
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'iso-8859-1']:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise DataIngestionError("Could not decode CSV file with any standard encoding")
            
            return {
                "data": df,
                "format": "csv",
                "rows": len(df),
                "columns": list(df.columns),
                "metadata": {
                    "file_path": str(file_path),
                    "file_size": file_path.stat().st_size
                }
            }
        except Exception as e:
            raise DataIngestionError(f"CSV ingestion failed: {str(e)}")
    
    def _ingest_excel(self, file_path: Path) -> Dict[str, Any]:
        """Ingest Excel file (.xlsx or .xls)."""
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            sheets_data = {}
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                sheets_data[sheet_name] = df
            
            # Use first sheet as primary data, or combine if multiple sheets
            primary_df = sheets_data[list(sheets_data.keys())[0]]
            
            return {
                "data": primary_df,
                "format": "excel",
                "rows": len(primary_df),
                "columns": list(primary_df.columns),
                "sheets": sheets_data,
                "metadata": {
                    "file_path": str(file_path),
                    "file_size": file_path.stat().st_size,
                    "sheet_names": list(sheets_data.keys())
                }
            }
        except Exception as e:
            raise DataIngestionError(f"Excel ingestion failed: {str(e)}")
    
    def _ingest_pdf(self, file_path: Path) -> Dict[str, Any]:
        """Ingest PDF file by extracting text and attempting to parse tables."""
        try:
            doc = fitz.open(file_path)
            text_content = []
            tables_data = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                text_content.append(text)
                
                # Attempt to extract tables from PDF
                tables = page.find_tables()
                for table in tables:
                    try:
                        table_df = table.to_pandas()
                        tables_data.append(table_df)
                    except:
                        pass
            
            # Combine all text
            full_text = "\n\n".join(text_content)
            
            # If tables found, use first table as primary data
            primary_df = tables_data[0] if tables_data else None
            
            # If no tables, create a simple DataFrame from text
            if primary_df is None:
                # Try to parse text into structured data
                lines = [line.strip() for line in full_text.split('\n') if line.strip()]
                primary_df = pd.DataFrame({"content": lines})
            
            return {
                "data": primary_df,
                "format": "pdf",
                "rows": len(primary_df) if primary_df is not None else 0,
                "columns": list(primary_df.columns) if primary_df is not None else [],
                "raw_text": full_text,
                "tables": tables_data,
                "metadata": {
                    "file_path": str(file_path),
                    "file_size": file_path.stat().st_size,
                    "pages": len(doc)
                }
            }
        except Exception as e:
            raise DataIngestionError(f"PDF ingestion failed: {str(e)}")
    
    def _ingest_docx(self, file_path: Path) -> Dict[str, Any]:
        """Ingest DOCX file by extracting text and tables."""
        try:
            doc = Document(file_path)
            text_content = []
            tables_data = []
            
            # Extract paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text.strip())
            
            # Extract tables
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    table_data.append(row_data)
                
                if table_data:
                    # First row as headers
                    headers = table_data[0]
                    df = pd.DataFrame(table_data[1:], columns=headers)
                    tables_data.append(df)
            
            full_text = "\n".join(text_content)
            
            # Use first table as primary data, or create DataFrame from text
            primary_df = tables_data[0] if tables_data else None
            
            if primary_df is None:
                lines = [line for line in text_content if line]
                primary_df = pd.DataFrame({"content": lines})
            
            return {
                "data": primary_df,
                "format": "docx",
                "rows": len(primary_df) if primary_df is not None else 0,
                "columns": list(primary_df.columns) if primary_df is not None else [],
                "raw_text": full_text,
                "tables": tables_data,
                "metadata": {
                    "file_path": str(file_path),
                    "file_size": file_path.stat().st_size
                }
            }
        except Exception as e:
            raise DataIngestionError(f"DOCX ingestion failed: {str(e)}")
    
    def standardize_data(self, ingested_data: Dict[str, Any]) -> pd.DataFrame:
        """
        Standardize ingested data into a common DataFrame format.
        Attempts to identify and standardize common financial columns.
        """
        df = ingested_data["data"].copy()
        
        # Common financial column name mappings
        column_mappings = {
            "revenue": ["revenue", "sales", "income", "total revenue"],
            "expenses": ["expenses", "costs", "total expenses"],
            "profit": ["profit", "net income", "net profit"],
            "assets": ["assets", "total assets"],
            "liabilities": ["liabilities", "total liabilities"],
            "equity": ["equity", "shareholders equity", "owner equity"],
            "date": ["date", "period", "year", "quarter"]
        }
        
        # Normalize column names (lowercase, remove spaces)
        df.columns = [col.lower().strip().replace(" ", "_") for col in df.columns]
        
        # Try to map columns to standard names
        for standard_name, variations in column_mappings.items():
            for col in df.columns:
                if any(var in col for var in variations):
                    if standard_name not in df.columns:
                        df.rename(columns={col: standard_name}, inplace=True)
                    break
        
        return df


def ingest_data(file_path: str) -> Dict[str, Any]:
    """
    Convenience function for data ingestion.
    
    Args:
        file_path: Path to the financial data file
        
    Returns:
        Dictionary containing standardized data and metadata
    """
    ingester = FinancialDataIngester()
    raw_data = ingester.ingest(file_path)
    standardized_df = ingester.standardize_data(raw_data)
    
    return {
        **raw_data,
        "standardized_data": standardized_df
    }




