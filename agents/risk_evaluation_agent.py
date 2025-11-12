"""
Risk Evaluation Agent (REA)
Responsible for analyzing financial stability, calculating risk indicators, stress-testing, and flagging potential risks.
"""
from agno.agent import Agent
from typing import Dict, Any, List
import pandas as pd
import logging

from config.settings import AGENT_TEMPERATURE
from config.model_factory import get_model

logger = logging.getLogger(__name__)


class RiskEvaluationAgent:
    """
    Risk Evaluation Agent specialized in financial risk analysis.
    """
    
    def __init__(self):
        """Initialize the Risk Evaluation Agent with Agno framework."""
        model = get_model()
        self.agent = Agent(
            name="Risk Evaluation Agent",
            role="Financial Risk Analyst",
            model=model,
            instructions="""
            You are a specialized Risk Evaluation Agent (REA). Your responsibilities include:
            
            1. Financial Stability Analysis:
               - Assess overall financial health and stability
               - Evaluate solvency and liquidity positions
               - Identify potential financial distress indicators
            
            2. Risk Indicator Calculation:
               - Debt-to-equity ratio analysis
               - Liquidity ratios (current ratio, quick ratio)
               - Leverage ratios
               - Coverage ratios (interest coverage, debt service coverage)
            
            3. Stress Testing:
               - Perform scenario analysis under adverse conditions
               - Test sensitivity to key assumptions
               - Evaluate resilience to market shocks
            
            4. Risk Flagging:
               - Identify and categorize risks (credit, market, operational, liquidity)
               - Prioritize risks by severity and likelihood
               - Provide early warning signals
            
            Always provide clear risk assessments with actionable recommendations.
            Format your responses in markdown with clear risk levels (Low/Medium/High/Critical).
            """,
            markdown=True,
        )
    
    def evaluate_risks(self, analysis_results: Dict[str, Any], raw_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Evaluate financial risks based on data analysis results.
        
        Args:
            analysis_results: Results from Data Analysis Agent
            raw_data: Optional raw data for additional context
            
        Returns:
            Dictionary containing risk evaluation results
        """
        logger.info("Risk Evaluation Agent: Starting risk evaluation...")
        
        df = analysis_results.get("cleaned_data")
        metrics = analysis_results.get("metrics", {})
        
        if df is None or df.empty:
            raise ValueError("No data provided for risk evaluation")
        
        # Calculate risk indicators
        risk_indicators = self._calculate_risk_indicators(df, metrics)
        
        # Perform stress testing
        stress_test_results = self._stress_test(df, metrics)
        
        # Flag potential risks
        risk_flags = self._flag_risks(risk_indicators, metrics, df)
        
        # Prepare summary for agent reasoning
        risk_summary = self._prepare_risk_summary(risk_indicators, risk_flags, stress_test_results)
        
        # Use agent to generate risk assessment
        agent_response = self.agent.run(
            f"""
            Evaluate the financial risks based on the following analysis:
            
            Financial Metrics:
            {self._format_metrics(metrics)}
            
            Risk Indicators:
            {self._format_risk_indicators(risk_indicators)}
            
            Risk Flags:
            {self._format_risk_flags(risk_flags)}
            
            Stress Test Results:
            {stress_test_results}
            
            Please provide:
            1. Overall risk assessment (Low/Medium/High/Critical)
            2. Key risk factors identified
            3. Specific risk indicators that are concerning
            4. Recommendations for risk mitigation
            """
        )
        
        results = {
            "risk_indicators": risk_indicators,
            "stress_test_results": stress_test_results,
            "risk_flags": risk_flags,
            "risk_assessment": agent_response.content if hasattr(agent_response, 'content') else str(agent_response),
            "overall_risk_level": self._determine_overall_risk_level(risk_flags, risk_indicators),
            "summary": risk_summary
        }
        
        logger.info("Risk Evaluation Agent: Risk evaluation complete")
        return results
    
    def _calculate_risk_indicators(self, df: pd.DataFrame, metrics: Dict[str, float]) -> Dict[str, float]:
        """Calculate various risk indicators."""
        risk_indicators = {}
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        # Try to identify key columns for risk calculation
        assets_col = None
        liabilities_col = None
        equity_col = None
        current_assets_col = None
        current_liabilities_col = None
        
        for col in df.columns:
            col_lower = col.lower()
            if 'asset' in col_lower and 'current' not in col_lower:
                assets_col = col
            if 'liabilit' in col_lower and 'current' not in col_lower:
                liabilities_col = col
            if 'equity' in col_lower:
                equity_col = col
            if 'current' in col_lower and 'asset' in col_lower:
                current_assets_col = col
            if 'current' in col_lower and 'liabilit' in col_lower:
                current_liabilities_col = col
        
        # Debt-to-Equity Ratio
        if liabilities_col and equity_col:
            liabilities = pd.to_numeric(df[liabilities_col], errors='coerce')
            equity = pd.to_numeric(df[equity_col], errors='coerce')
            valid_mask = liabilities.notna() & equity.notna() & (equity != 0)
            if valid_mask.any():
                risk_indicators['debt_to_equity'] = (liabilities[valid_mask] / equity[valid_mask]).mean()
        
        # Current Ratio (Liquidity)
        if current_assets_col and current_liabilities_col:
            current_assets = pd.to_numeric(df[current_assets_col], errors='coerce')
            current_liabilities = pd.to_numeric(df[current_liabilities_col], errors='coerce')
            valid_mask = current_assets.notna() & current_liabilities.notna() & (current_liabilities != 0)
            if valid_mask.any():
                risk_indicators['current_ratio'] = (current_assets[valid_mask] / current_liabilities[valid_mask]).mean()
        
        # Leverage Ratio
        if assets_col and equity_col:
            assets = pd.to_numeric(df[assets_col], errors='coerce')
            equity = pd.to_numeric(df[equity_col], errors='coerce')
            valid_mask = assets.notna() & equity.notna() & (equity != 0)
            if valid_mask.any():
                risk_indicators['leverage_ratio'] = (assets[valid_mask] / equity[valid_mask]).mean()
        
        # Use metrics from DAA if available
        if 'debt_to_equity' in metrics:
            risk_indicators['debt_to_equity'] = metrics['debt_to_equity']
        
        return risk_indicators
    
    def _stress_test(self, df: pd.DataFrame, metrics: Dict[str, float]) -> Dict[str, Any]:
        """Perform stress testing scenarios."""
        stress_results = {}
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) == 0:
            return stress_results
        
        # Scenario 1: 20% revenue decline
        revenue_col = None
        for col in df.columns:
            if 'revenue' in col.lower() or 'sales' in col.lower():
                revenue_col = col
                break
        
        if revenue_col:
            revenue_values = pd.to_numeric(df[revenue_col], errors='coerce').dropna()
            if len(revenue_values) > 0:
                base_revenue = revenue_values.iloc[-1]
                stressed_revenue = base_revenue * 0.8  # 20% decline
                stress_results['scenario_20pct_revenue_decline'] = {
                    'stressed_value': stressed_revenue,
                    'impact': 'High' if base_revenue > 0 else 'N/A'
                }
        
        # Scenario 2: 30% cost increase
        expense_col = None
        for col in df.columns:
            if 'expense' in col.lower() or 'cost' in col.lower():
                expense_col = col
                break
        
        if expense_col:
            expense_values = pd.to_numeric(df[expense_col], errors='coerce').dropna()
            if len(expense_values) > 0:
                base_expense = expense_values.iloc[-1]
                stressed_expense = base_expense * 1.3  # 30% increase
                stress_results['scenario_30pct_cost_increase'] = {
                    'stressed_value': stressed_expense,
                    'impact': 'High' if base_expense > 0 else 'N/A'
                }
        
        return stress_results
    
    def _flag_risks(self, risk_indicators: Dict[str, float], metrics: Dict[str, float], df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Flag potential risks based on indicators."""
        flags = []
        
        # High debt-to-equity ratio
        if 'debt_to_equity' in risk_indicators:
            de_ratio = risk_indicators['debt_to_equity']
            if de_ratio > 2.0:
                flags.append({
                    'type': 'Credit Risk',
                    'severity': 'High',
                    'indicator': 'Debt-to-Equity Ratio',
                    'value': de_ratio,
                    'description': f'High debt-to-equity ratio ({de_ratio:.2f}) indicates high financial leverage'
                })
            elif de_ratio > 1.0:
                flags.append({
                    'type': 'Credit Risk',
                    'severity': 'Medium',
                    'indicator': 'Debt-to-Equity Ratio',
                    'value': de_ratio,
                    'description': f'Moderate debt-to-equity ratio ({de_ratio:.2f})'
                })
        
        # Low current ratio (liquidity risk)
        if 'current_ratio' in risk_indicators:
            cr = risk_indicators['current_ratio']
            if cr < 1.0:
                flags.append({
                    'type': 'Liquidity Risk',
                    'severity': 'High',
                    'indicator': 'Current Ratio',
                    'value': cr,
                    'description': f'Low current ratio ({cr:.2f}) indicates potential liquidity issues'
                })
            elif cr < 1.5:
                flags.append({
                    'type': 'Liquidity Risk',
                    'severity': 'Medium',
                    'indicator': 'Current Ratio',
                    'value': cr,
                    'description': f'Moderate current ratio ({cr:.2f})'
                })
        
        # Negative profit margin
        if 'profit_margin' in metrics:
            pm = metrics['profit_margin']
            if pm < 0:
                flags.append({
                    'type': 'Profitability Risk',
                    'severity': 'High',
                    'indicator': 'Profit Margin',
                    'value': pm,
                    'description': f'Negative profit margin ({pm:.2f}%) indicates losses'
                })
            elif pm < 5:
                flags.append({
                    'type': 'Profitability Risk',
                    'severity': 'Medium',
                    'indicator': 'Profit Margin',
                    'value': pm,
                    'description': f'Low profit margin ({pm:.2f}%)'
                })
        
        # High leverage
        if 'leverage_ratio' in risk_indicators:
            lr = risk_indicators['leverage_ratio']
            if lr > 3.0:
                flags.append({
                    'type': 'Leverage Risk',
                    'severity': 'High',
                    'indicator': 'Leverage Ratio',
                    'value': lr,
                    'description': f'High leverage ratio ({lr:.2f}) indicates high financial risk'
                })
        
        return flags
    
    def _determine_overall_risk_level(self, risk_flags: List[Dict[str, Any]], risk_indicators: Dict[str, float]) -> str:
        """Determine overall risk level based on flags and indicators."""
        if not risk_flags:
            return "Low"
        
        high_risk_count = sum(1 for flag in risk_flags if flag['severity'] == 'High')
        medium_risk_count = sum(1 for flag in risk_flags if flag['severity'] == 'Medium')
        
        if high_risk_count >= 2:
            return "Critical"
        elif high_risk_count >= 1:
            return "High"
        elif medium_risk_count >= 2:
            return "Medium"
        else:
            return "Low"
    
    def _prepare_risk_summary(self, risk_indicators: Dict[str, float], risk_flags: List[Dict[str, Any]], stress_test_results: Dict[str, Any]) -> str:
        """Prepare a summary of risk evaluation."""
        summary = f"""
        Risk Evaluation Summary:
        - Risk indicators calculated: {len(risk_indicators)}
        - Risk flags raised: {len(risk_flags)}
        - Stress test scenarios: {len(stress_test_results)}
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
    
    def _format_risk_indicators(self, risk_indicators: Dict[str, float]) -> str:
        """Format risk indicators for display."""
        formatted = []
        for key, value in risk_indicators.items():
            if isinstance(value, float):
                formatted.append(f"- {key}: {value:.2f}")
            else:
                formatted.append(f"- {key}: {value}")
        return "\n".join(formatted)
    
    def _format_risk_flags(self, risk_flags: List[Dict[str, Any]]) -> str:
        """Format risk flags for display."""
        if not risk_flags:
            return "No significant risk flags identified."
        
        formatted = []
        for flag in risk_flags:
            formatted.append(
                f"- [{flag['severity']}] {flag['type']}: {flag['description']}"
            )
        return "\n".join(formatted)


def create_risk_evaluation_agent() -> RiskEvaluationAgent:
    """Factory function to create a Risk Evaluation Agent instance."""
    return RiskEvaluationAgent()


