"""
Market Strategy Agent (MSA)
Responsible for contextualizing financial data within the broader market, suggesting competitive positioning,
evaluating investment opportunities, and formulating strategic recommendations.
"""
from agno.agent import Agent
from typing import Dict, Any, List
import pandas as pd
import logging

from config.settings import AGENT_TEMPERATURE
from config.model_factory import get_model

logger = logging.getLogger(__name__)


class MarketStrategyAgent:
    """
    Market Strategy Agent specialized in market analysis and strategic recommendations.
    """
    
    def __init__(self):
        """Initialize the Market Strategy Agent with Agno framework."""
        model = get_model()
        self.agent = Agent(
            name="Market Strategy Agent",
            role="Market Strategy Consultant",
            model=model,
            instructions="""
            You are a specialized Market Strategy Agent (MSA). Your responsibilities include:
            
            1. Market Contextualization:
               - Analyze financial performance relative to industry benchmarks
               - Evaluate competitive positioning
               - Assess market trends and their impact
            
            2. Competitive Positioning:
               - Identify competitive advantages and disadvantages
               - Suggest positioning strategies
               - Recommend differentiation approaches
            
            3. Investment Opportunity Evaluation:
               - Assess growth potential
               - Evaluate investment attractiveness
               - Identify strategic opportunities
            
            4. Strategic Recommendations:
               - Formulate actionable strategic recommendations
               - Prioritize initiatives
               - Provide implementation guidance
            
            Always provide strategic insights that are:
            - Data-driven and evidence-based
            - Actionable and specific
            - Aligned with financial performance and risk profile
            - Considerate of market dynamics
            
            Format your responses in markdown with clear sections and recommendations.
            """,
            markdown=True,
        )
    
    def develop_strategy(
        self,
        analysis_results: Dict[str, Any],
        risk_results: Dict[str, Any],
        raw_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Develop market strategy based on analysis and risk evaluation results.
        
        Args:
            analysis_results: Results from Data Analysis Agent
            risk_results: Results from Risk Evaluation Agent
            raw_data: Optional raw data for additional context
            
        Returns:
            Dictionary containing strategic recommendations
        """
        logger.info("Market Strategy Agent: Developing strategic recommendations...")
        
        metrics = analysis_results.get("metrics", {})
        trends = analysis_results.get("trends", {})
        risk_level = risk_results.get("overall_risk_level", "Unknown")
        risk_flags = risk_results.get("risk_flags", [])
        
        # Analyze competitive positioning
        competitive_analysis = self._analyze_competitive_position(metrics, trends)
        
        # Evaluate investment opportunities
        investment_opportunities = self._evaluate_investment_opportunities(metrics, risk_level)
        
        # Formulate strategic recommendations
        strategic_recommendations = self._formulate_recommendations(
            metrics, trends, risk_level, risk_flags, competitive_analysis
        )
        
        # Prepare summary for agent reasoning
        strategy_summary = self._prepare_strategy_summary(
            competitive_analysis, investment_opportunities, strategic_recommendations
        )
        
        # Use agent to generate comprehensive strategy
        agent_response = self.agent.run(
            f"""
            Develop a comprehensive market strategy based on the following analysis:
            
            Financial Performance Metrics:
            {self._format_metrics(metrics)}
            
            Identified Trends:
            {self._format_trends(trends)}
            
            Risk Assessment:
            - Overall Risk Level: {risk_level}
            - Risk Flags: {len(risk_flags)} identified
            
            Competitive Analysis:
            {competitive_analysis}
            
            Investment Opportunities:
            {self._format_investment_opportunities(investment_opportunities)}
            
            Please provide:
            1. Market positioning assessment
            2. Competitive advantages and challenges
            3. Strategic recommendations (prioritized)
            4. Investment opportunities and considerations
            5. Implementation roadmap suggestions
            """
        )
        
        results = {
            "competitive_analysis": competitive_analysis,
            "investment_opportunities": investment_opportunities,
            "strategic_recommendations": strategic_recommendations,
            "strategy_insights": agent_response.content if hasattr(agent_response, 'content') else str(agent_response),
            "summary": strategy_summary
        }
        
        logger.info("Market Strategy Agent: Strategy development complete")
        return results
    
    def _analyze_competitive_position(self, metrics: Dict[str, float], trends: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze competitive positioning based on metrics and trends."""
        analysis = {
            "strengths": [],
            "weaknesses": [],
            "positioning": "Neutral"
        }
        
        # Analyze profit margin
        if 'profit_margin' in metrics:
            pm = metrics['profit_margin']
            if pm > 15:
                analysis["strengths"].append("Strong profitability (high profit margin)")
                analysis["positioning"] = "Strong"
            elif pm < 5:
                analysis["weaknesses"].append("Low profitability (thin profit margins)")
                analysis["positioning"] = "Weak"
        
        # Analyze revenue growth
        if 'revenue_growth' in metrics:
            rg = metrics['revenue_growth']
            if rg > 10:
                analysis["strengths"].append("Strong revenue growth")
            elif rg < 0:
                analysis["weaknesses"].append("Declining revenue")
        
        # Analyze trends
        increasing_trends = [k for k, v in trends.items() if v == "increasing"]
        decreasing_trends = [k for k, v in trends.items() if v == "decreasing"]
        
        if len(increasing_trends) > len(decreasing_trends):
            analysis["strengths"].append("Positive trend in key metrics")
        elif len(decreasing_trends) > len(increasing_trends):
            analysis["weaknesses"].append("Negative trends in key metrics")
        
        return analysis
    
    def _evaluate_investment_opportunities(self, metrics: Dict[str, float], risk_level: str) -> List[Dict[str, Any]]:
        """Evaluate investment opportunities."""
        opportunities = []
        
        # Growth opportunity
        if 'revenue_growth' in metrics and metrics['revenue_growth'] > 5:
            opportunities.append({
                "type": "Growth Investment",
                "attractiveness": "High" if metrics['revenue_growth'] > 15 else "Medium",
                "description": "Strong revenue growth indicates expansion potential",
                "considerations": "Monitor market saturation and competition"
            })
        
        # Efficiency opportunity
        if 'profit_margin' in metrics and metrics['profit_margin'] > 10:
            opportunities.append({
                "type": "Efficiency Optimization",
                "attractiveness": "Medium",
                "description": "Good profitability suggests room for operational improvements",
                "considerations": "Focus on cost optimization and process efficiency"
            })
        
        # Risk-adjusted opportunity
        if risk_level in ["Low", "Medium"]:
            opportunities.append({
                "type": "Risk-Adjusted Investment",
                "attractiveness": "High" if risk_level == "Low" else "Medium",
                "description": f"Manageable risk profile ({risk_level})",
                "considerations": "Suitable for strategic investments"
            })
        
        return opportunities
    
    def _formulate_recommendations(
        self,
        metrics: Dict[str, float],
        trends: Dict[str, Any],
        risk_level: str,
        risk_flags: List[Dict[str, Any]],
        competitive_analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Formulate strategic recommendations."""
        recommendations = []
        
        # Risk mitigation recommendations
        if risk_level in ["High", "Critical"]:
            recommendations.append({
                "priority": "High",
                "category": "Risk Management",
                "recommendation": "Implement immediate risk mitigation strategies",
                "actions": [
                    "Review and reduce leverage if debt-to-equity is high",
                    "Improve liquidity position",
                    "Diversify revenue streams"
                ]
            })
        
        # Growth recommendations
        if 'revenue_growth' in metrics:
            if metrics['revenue_growth'] > 10:
                recommendations.append({
                    "priority": "Medium",
                    "category": "Growth Strategy",
                    "recommendation": "Capitalize on strong growth momentum",
                    "actions": [
                        "Invest in market expansion",
                        "Scale operations efficiently",
                        "Strengthen market position"
                    ]
                })
            elif metrics['revenue_growth'] < 0:
                recommendations.append({
                    "priority": "High",
                    "category": "Turnaround Strategy",
                    "recommendation": "Address revenue decline urgently",
                    "actions": [
                        "Analyze root causes of decline",
                        "Develop new revenue streams",
                        "Optimize pricing strategy"
                    ]
                })
        
        # Profitability recommendations
        if 'profit_margin' in metrics:
            if metrics['profit_margin'] < 5:
                recommendations.append({
                    "priority": "High",
                    "category": "Profitability Improvement",
                    "recommendation": "Improve profit margins",
                    "actions": [
                        "Review cost structure",
                        "Optimize pricing",
                        "Improve operational efficiency"
                    ]
                })
        
        # Competitive positioning recommendations
        if competitive_analysis["positioning"] == "Weak":
            recommendations.append({
                "priority": "Medium",
                "category": "Competitive Positioning",
                "recommendation": "Strengthen competitive position",
                "actions": [
                    "Identify and leverage competitive advantages",
                    "Address competitive weaknesses",
                    "Differentiate value proposition"
                ]
            })
        
        return recommendations
    
    def _prepare_strategy_summary(
        self,
        competitive_analysis: Dict[str, Any],
        investment_opportunities: List[Dict[str, Any]],
        strategic_recommendations: List[Dict[str, Any]]
    ) -> str:
        """Prepare a summary of strategy development."""
        summary = f"""
        Market Strategy Summary:
        - Competitive Position: {competitive_analysis.get('positioning', 'Unknown')}
        - Strengths Identified: {len(competitive_analysis.get('strengths', []))}
        - Weaknesses Identified: {len(competitive_analysis.get('weaknesses', []))}
        - Investment Opportunities: {len(investment_opportunities)}
        - Strategic Recommendations: {len(strategic_recommendations)}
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
    
    def _format_trends(self, trends: Dict[str, Any]) -> str:
        """Format trends for display."""
        formatted = []
        for key, value in trends.items():
            formatted.append(f"- {key}: {value}")
        return "\n".join(formatted)
    
    def _format_investment_opportunities(self, opportunities: List[Dict[str, Any]]) -> str:
        """Format investment opportunities for display."""
        if not opportunities:
            return "No significant investment opportunities identified."
        
        formatted = []
        for opp in opportunities:
            formatted.append(
                f"- [{opp['attractiveness']}] {opp['type']}: {opp['description']}"
            )
        return "\n".join(formatted)


def create_market_strategy_agent() -> MarketStrategyAgent:
    """Factory function to create a Market Strategy Agent instance."""
    return MarketStrategyAgent()


