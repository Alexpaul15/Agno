"""
Data Analysis Agent (DAA)
Responsible for data cleaning, calculating key metrics, identifying trends, and generating visualizations.
"""
from agno.agent import Agent
from typing import Dict, Any
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import logging

from config.settings import AGENT_TEMPERATURE, METRICS_TO_CALCULATE, OUTPUT_DIR
from config.model_factory import get_model

logger = logging.getLogger(__name__)

# Set style for visualizations
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class DataAnalysisAgent:
    """
    Data Analysis Agent specialized in financial data analysis.
    """
    
    def __init__(self):
        """Initialize the Data Analysis Agent with Agno framework."""
        model = get_model()
        self.agent = Agent(
            name="Data Analysis Agent",
            role="Financial Data Analyst",
            model=model,
            instructions="""
            You are a specialized Financial Data Analysis Agent (DAA). Your responsibilities include:
            
            1. Data Cleaning and Validation:
               - Identify and handle missing values, outliers, and inconsistencies
               - Validate data types and formats
               - Ensure data integrity and completeness
            
            2. Key Financial Metrics Calculation:
               - Revenue growth rates (YoY, QoQ)
               - Profit margins (gross, operating, net)
               - Efficiency ratios
               - Performance indicators
            
            3. Trend Analysis:
               - Identify patterns and trends in financial data
               - Detect anomalies and significant changes
               - Analyze seasonal patterns if applicable
            
            4. Visualization Generation:
               - Create clear, professional charts and graphs
               - Generate time series plots for trends
               - Create comparative visualizations
            
            Always provide clear, data-driven insights and ensure all calculations are accurate.
            Format your responses in markdown for better readability.
            """,
            markdown=True,
        )
        self.output_dir = OUTPUT_DIR / "visualizations"
        self.output_dir.mkdir(exist_ok=True, parents=True)
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform comprehensive data analysis.
        
        Args:
            data: Dictionary containing ingested and standardized financial data
            
        Returns:
            Dictionary containing analysis results, metrics, and visualization paths
        """
        logger.info("Data Analysis Agent: Starting analysis...")
        
        df = data.get("standardized_data", data.get("data"))
        
        if df is None or df.empty:
            raise ValueError("No data provided for analysis")
        
        # Data cleaning
        cleaned_df = self._clean_data(df)
        
        # Calculate metrics
        metrics = self._calculate_metrics(cleaned_df)
        
        # Identify trends
        trends = self._identify_trends(cleaned_df)
        
        # Generate visualizations
        viz_paths = self._generate_visualizations(cleaned_df, metrics)
        
        # Prepare analysis summary for agent reasoning
        analysis_summary = self._prepare_analysis_summary(cleaned_df, metrics, trends)
        
        # Use agent to generate insights
        agent_response = self.agent.run(
            f"""
            Analyze the following financial data and provide insights:
            
            Data Summary:
            - Rows: {len(cleaned_df)}
            - Columns: {list(cleaned_df.columns)}
            
            Calculated Metrics:
            {self._format_metrics(metrics)}
            
            Identified Trends:
            {trends}
            
            Please provide:
            1. Key findings from the data
            2. Notable patterns or anomalies
            3. Recommendations for further analysis
            """
        )
        
        results = {
            "cleaned_data": cleaned_df,
            "metrics": metrics,
            "trends": trends,
            "visualizations": viz_paths,
            "insights": agent_response.content if hasattr(agent_response, 'content') else str(agent_response),
            "summary": analysis_summary
        }
        
        logger.info("Data Analysis Agent: Analysis complete")
        return results
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and preprocess the financial data."""
        df_clean = df.copy()
        
        # Remove completely empty rows and columns
        df_clean = df_clean.dropna(how='all').dropna(axis=1, how='all')
        
        # Convert numeric columns
        numeric_columns = df_clean.select_dtypes(include=['object']).columns
        for col in numeric_columns:
            try:
                # Try to convert to numeric, removing currency symbols and commas
                df_clean[col] = df_clean[col].astype(str).str.replace('$', '').str.replace(',', '').str.replace('(', '-').str.replace(')', '')
                df_clean[col] = pd.to_numeric(df_clean[col], errors='ignore')
            except:
                pass
        
        return df_clean
    
    def _calculate_metrics(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate key financial metrics."""
        metrics = {}
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) == 0:
            return metrics
        
        # Try to identify key columns
        revenue_col = None
        profit_col = None
        assets_col = None
        liabilities_col = None
        equity_col = None
        
        for col in df.columns:
            col_lower = col.lower()
            if 'revenue' in col_lower or 'sales' in col_lower:
                revenue_col = col
            if 'profit' in col_lower or 'income' in col_lower:
                profit_col = col
            if 'asset' in col_lower:
                assets_col = col
            if 'liabilit' in col_lower:
                liabilities_col = col
            if 'equity' in col_lower:
                equity_col = col
        
        # Calculate metrics if columns are found
        if revenue_col and len(df) > 1:
            revenue_values = pd.to_numeric(df[revenue_col], errors='coerce').dropna()
            if len(revenue_values) > 1:
                metrics['revenue_growth'] = ((revenue_values.iloc[-1] - revenue_values.iloc[0]) / revenue_values.iloc[0]) * 100
        
        if profit_col and revenue_col:
            profit_values = pd.to_numeric(df[profit_col], errors='coerce')
            revenue_values = pd.to_numeric(df[revenue_col], errors='coerce')
            valid_mask = profit_values.notna() & revenue_values.notna() & (revenue_values != 0)
            if valid_mask.any():
                profit_margin = (profit_values[valid_mask] / revenue_values[valid_mask]) * 100
                metrics['profit_margin'] = profit_margin.mean()
        
        if assets_col and liabilities_col:
            assets = pd.to_numeric(df[assets_col], errors='coerce')
            liabilities = pd.to_numeric(df[liabilities_col], errors='coerce')
            valid_mask = assets.notna() & liabilities.notna() & (liabilities != 0)
            if valid_mask.any():
                debt_to_equity = (liabilities[valid_mask] / assets[valid_mask])
                metrics['debt_to_equity'] = debt_to_equity.mean()
        
        # Basic statistics for all numeric columns
        for col in numeric_cols:
            col_stats = df[col].describe()
            metrics[f'{col}_mean'] = col_stats.get('mean', 0)
            metrics[f'{col}_std'] = col_stats.get('std', 0)
        
        return metrics
    
    def _identify_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Identify trends in the financial data."""
        trends = {}
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        for col in numeric_cols:
            values = df[col].dropna()
            if len(values) > 1:
                # Simple trend: increasing, decreasing, or stable
                if values.iloc[-1] > values.iloc[0]:
                    trends[col] = "increasing"
                elif values.iloc[-1] < values.iloc[0]:
                    trends[col] = "decreasing"
                else:
                    trends[col] = "stable"
        
        return trends
    
    def _generate_visualizations(self, df: pd.DataFrame, metrics: Dict[str, float]) -> Dict[str, str]:
        """Generate visualizations for the financial data."""
        viz_paths = {}
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) == 0:
            return viz_paths
        
        # Time series plot for first numeric column
        if len(numeric_cols) > 0:
            try:
                fig, ax = plt.subplots(figsize=(12, 6))
                col = numeric_cols[0]
                df[col].plot(ax=ax, kind='line', marker='o')
                ax.set_title(f'Time Series: {col}', fontsize=14, fontweight='bold')
                ax.set_xlabel('Index')
                ax.set_ylabel(col)
                ax.grid(True, alpha=0.3)
                plt.tight_layout()
                
                path = self.output_dir / f"timeseries_{col}.png"
                plt.savefig(path, dpi=300, bbox_inches='tight')
                plt.close()
                viz_paths['timeseries'] = str(path)
            except Exception as e:
                logger.warning(f"Could not generate timeseries plot: {e}")
        
        # Distribution plot
        if len(numeric_cols) > 0:
            try:
                fig, ax = plt.subplots(figsize=(10, 6))
                col = numeric_cols[0]
                df[col].hist(ax=ax, bins=20, edgecolor='black')
                ax.set_title(f'Distribution: {col}', fontsize=14, fontweight='bold')
                ax.set_xlabel(col)
                ax.set_ylabel('Frequency')
                plt.tight_layout()
                
                path = self.output_dir / "distribution.png"
                plt.savefig(path, dpi=300, bbox_inches='tight')
                plt.close()
                viz_paths['distribution'] = str(path)
            except Exception as e:
                logger.warning(f"Could not generate distribution plot: {e}")
        
        return viz_paths
    
    def _prepare_analysis_summary(self, df: pd.DataFrame, metrics: Dict[str, float], trends: Dict[str, Any]) -> str:
        """Prepare a summary of the analysis."""
        summary = f"""
        Data Analysis Summary:
        - Dataset shape: {df.shape}
        - Columns analyzed: {list(df.columns)}
        - Metrics calculated: {len(metrics)}
        - Trends identified: {len(trends)}
        """
        return summary
    
    def _format_metrics(self, metrics: Dict[str, float]) -> str:
        """Format metrics for display."""
        formatted = []
        for key, value in metrics.items():
            if isinstance(value, float):
                formatted.append(f"- {key}: {value:.2f}")
            else:
                formatted.append(f"- {key}: {value}")
        return "\n".join(formatted)


def create_data_analysis_agent() -> DataAnalysisAgent:
    """Factory function to create a Data Analysis Agent instance."""
    return DataAnalysisAgent()


