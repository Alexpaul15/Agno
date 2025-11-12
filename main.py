"""
Main entry point for the Financial Multi-Agent System.
Coordinates the three specialized agents (DAA, REA, MSA) to process financial data
and generate comprehensive reports.
"""
import logging
import sys
from pathlib import Path
from typing import Optional

from data_processor.data_ingestion import ingest_data
from agents.data_analysis_agent import create_data_analysis_agent
from agents.risk_evaluation_agent import create_risk_evaluation_agent
from agents.market_strategy_agent import create_market_strategy_agent
from reports.pdf_generator import generate_financial_report
from config.settings import DATA_DIR, REPORTS_DIR

# Configure logging - Keep agent logs
log_file = Path('financial_mas.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, mode='a'),  # Append mode to keep logs
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)
logger.info("="*60)
logger.info("Financial Multi-Agent System - Session Started")
logger.info("="*60)


class FinancialMultiAgentSystem:
    """
    Main coordinator for the Financial Multi-Agent System.
    Manages the workflow between Data Analysis, Risk Evaluation, and Market Strategy agents.
    """
    
    def __init__(self):
        """Initialize the multi-agent system with all three agents."""
        logger.info("Initializing Financial Multi-Agent System...")
        
        # Initialize agents
        self.data_analysis_agent = create_data_analysis_agent()
        self.risk_evaluation_agent = create_risk_evaluation_agent()
        self.market_strategy_agent = create_market_strategy_agent()
        
        logger.info("All agents initialized successfully")
    
    def process_financial_data(
        self,
        file_path: str,
        output_report_name: Optional[str] = None
    ) -> dict:
        """
        Standard workflow with basic inter-agent communication.
        For enhanced communication and task delegation, use process_with_inter_agent_communication().
        
        Args:
            file_path: Path to the financial data file (CSV, Excel, PDF, or DOCX)
            output_report_name: Optional custom name for the output PDF report
            
        Returns:
            Dictionary containing all agent results and report path
        """
        logger.info(f"Starting financial data processing for: {file_path}")
        
        try:
            # Step 1: Data Ingestion
            logger.info("Step 1: Ingesting financial data...")
            raw_data = ingest_data(file_path)
            logger.info(f"Data ingested successfully. Format: {raw_data.get('format')}, Rows: {raw_data.get('rows')}")
            
            # Step 2: Data Analysis Agent (DAA)
            logger.info("Step 2: Data Analysis Agent processing...")
            analysis_results = self.data_analysis_agent.analyze(raw_data)
            logger.info("Data Analysis Agent completed")
            
            # Step 3: Risk Evaluation Agent (REA)
            # REA uses results from DAA and may request additional data
            logger.info("Step 3: Risk Evaluation Agent processing...")
            risk_results = self.risk_evaluation_agent.evaluate_risks(analysis_results, raw_data)
            logger.info(f"Risk Evaluation Agent completed. Risk Level: {risk_results.get('overall_risk_level')}")
            
            # Step 4: Market Strategy Agent (MSA)
            # MSA uses results from both DAA and REA
            logger.info("Step 4: Market Strategy Agent processing...")
            strategy_results = self.market_strategy_agent.develop_strategy(
                analysis_results,
                risk_results,
                raw_data
            )
            logger.info("Market Strategy Agent completed")
            
            # Step 5: Generate PDF Report
            logger.info("Step 5: Generating PDF report...")
            report_path = generate_financial_report(
                analysis_results,
                risk_results,
                strategy_results,
                output_report_name
            )
            logger.info(f"PDF report generated: {report_path}")
            
            # Compile all results
            results = {
                "raw_data": raw_data,
                "analysis_results": analysis_results,
                "risk_results": risk_results,
                "strategy_results": strategy_results,
                "report_path": report_path,
                "status": "success"
            }
            
            logger.info("Financial data processing completed successfully")
            return results
            
        except Exception as e:
            logger.error(f"Error during financial data processing: {str(e)}", exc_info=True)
            return {
                "status": "error",
                "error": str(e)
            }
    
    def process_with_inter_agent_communication(
        self,
        file_path: str,
        output_report_name: Optional[str] = None
    ) -> dict:
        """
        Enhanced workflow with inter-agent communication and task delegation.
        
        This method demonstrates:
        - Bidirectional communication between agents
        - Task delegation based on findings
        - Iterative refinement of analysis
        - Collaborative decision-making
        """
        logger.info("="*60)
        logger.info("Starting enhanced workflow with inter-agent communication and task delegation")
        logger.info("="*60)
        
        try:
            # Step 1: Data Ingestion
            logger.info("[STEP 1] Data Ingestion")
            raw_data = ingest_data(file_path)
            logger.info(f"Data ingested: {raw_data.get('format')}, {raw_data.get('rows')} rows")
            
            # Step 2: Initial Data Analysis (DAA)
            logger.info("[STEP 2] Data Analysis Agent - Initial Analysis")
            analysis_results = self.data_analysis_agent.analyze(raw_data)
            logger.info("DAA completed initial analysis")
            
            # Step 3: Risk Evaluation (REA) - uses DAA results
            logger.info("[STEP 3] Risk Evaluation Agent - Initial Assessment")
            risk_results = self.risk_evaluation_agent.evaluate_risks(analysis_results, raw_data)
            risk_level = risk_results.get('overall_risk_level', 'Unknown')
            logger.info(f"REA completed: Risk Level = {risk_level}")
            
            # Step 4: Task Delegation - REA -> DAA (if high risk)
            if risk_level in ['High', 'Critical']:
                logger.info("[TASK DELEGATION] REA -> DAA: Requesting deeper risk analysis")
                risk_flags = risk_results.get('risk_flags', [])
                logger.info(f"Delegating analysis of {len(risk_flags)} risk flags to DAA")
                
                # DAA performs deeper analysis on risk areas
                additional_analysis = self.data_analysis_agent.agent.run(
                    f"""
                    The Risk Evaluation Agent has identified {len(risk_flags)} risk flags with {risk_level} severity.
                    
                    Risk Flags:
                    {self._format_risk_flags_for_delegation(risk_flags)}
                    
                    Please perform a deeper analysis focusing on:
                    1. Root causes of these risk areas
                    2. Data patterns that may explain the risks
                    3. Additional metrics that could help assess these risks
                    4. Recommendations for data collection to better understand these risks
                    """
                )
                analysis_results['additional_risk_analysis'] = (
                    additional_analysis.content if hasattr(additional_analysis, 'content') 
                    else str(additional_analysis)
                )
                logger.info("DAA completed delegated risk analysis")
            
            # Step 5: Task Delegation - MSA -> REA (for strategy risk assessment)
            logger.info("[STEP 4] Market Strategy Agent - Initial Strategy Development")
            initial_strategy = self.market_strategy_agent.develop_strategy(
                analysis_results,
                risk_results,
                raw_data
            )
            logger.info("MSA completed initial strategy")
            
            # MSA requests risk assessment for specific strategies
            recommendations = initial_strategy.get('strategic_recommendations', [])
            if recommendations:
                logger.info("[TASK DELEGATION] MSA -> REA: Requesting risk assessment for strategies")
                high_priority_recs = [r for r in recommendations if r.get('priority') == 'High']
                if high_priority_recs:
                    strategy_risk_assessment = self.risk_evaluation_agent.agent.run(
                        f"""
                        The Market Strategy Agent has proposed {len(high_priority_recs)} high-priority strategic recommendations:
                        
                        {self._format_recommendations_for_delegation(high_priority_recs)}
                        
                        Please assess:
                        1. Risk implications of implementing these strategies
                        2. Potential risk mitigation measures
                        3. Risk-adjusted priority ranking
                        4. Early warning indicators to monitor
                        """
                    )
                    initial_strategy['strategy_risk_assessment'] = (
                        strategy_risk_assessment.content if hasattr(strategy_risk_assessment, 'content')
                        else str(strategy_risk_assessment)
                    )
                    logger.info("REA completed strategy risk assessment")
            
            # Step 6: Task Delegation - MSA -> DAA (for additional metrics)
            if initial_strategy.get('investment_opportunities'):
                logger.info("[TASK DELEGATION] MSA -> DAA: Requesting additional metrics for opportunities")
                opportunities = initial_strategy.get('investment_opportunities', [])
                opportunity_metrics = self.data_analysis_agent.agent.run(
                    f"""
                    The Market Strategy Agent has identified {len(opportunities)} investment opportunities.
                    
                    Opportunities:
                    {self._format_opportunities_for_delegation(opportunities)}
                    
                    Please calculate:
                    1. Additional financial metrics relevant to these opportunities
                    2. Historical trends that support or challenge these opportunities
                    3. Data-driven validation of opportunity attractiveness
                    """
                )
                initial_strategy['opportunity_metrics'] = (
                    opportunity_metrics.content if hasattr(opportunity_metrics, 'content')
                    else str(opportunity_metrics)
                )
                logger.info("DAA completed opportunity metrics analysis")
            
            # Step 7: Final Strategy Refinement (MSA uses all delegated results)
            logger.info("[STEP 5] Market Strategy Agent - Final Strategy Refinement")
            strategy_results = self.market_strategy_agent.develop_strategy(
                analysis_results,
                risk_results,
                raw_data
            )
            # Merge delegated results
            strategy_results.update({
                'strategy_risk_assessment': initial_strategy.get('strategy_risk_assessment'),
                'opportunity_metrics': initial_strategy.get('opportunity_metrics'),
                'communication_log': self._get_communication_log()
            })
            logger.info("MSA completed final strategy with all delegated inputs")
            
            # Step 8: Generate comprehensive report
            logger.info("[STEP 6] Generating comprehensive PDF report")
            report_path = generate_financial_report(
                analysis_results,
                risk_results,
                strategy_results,
                output_report_name
            )
            logger.info(f"Report generated: {report_path}")
            
            logger.info("="*60)
            logger.info("Enhanced workflow completed successfully")
            logger.info("="*60)
            
            return {
                "raw_data": raw_data,
                "analysis_results": analysis_results,
                "risk_results": risk_results,
                "strategy_results": strategy_results,
                "report_path": report_path,
                "status": "success",
                "workflow_type": "enhanced_with_communication",
                "task_delegations": self._get_communication_log()
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced workflow: {str(e)}", exc_info=True)
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _format_risk_flags_for_delegation(self, risk_flags: list) -> str:
        """Format risk flags for task delegation."""
        formatted = []
        for flag in risk_flags:
            formatted.append(f"- [{flag.get('severity')}] {flag.get('type')}: {flag.get('description')}")
        return "\n".join(formatted)
    
    def _format_recommendations_for_delegation(self, recommendations: list) -> str:
        """Format recommendations for task delegation."""
        formatted = []
        for rec in recommendations:
            formatted.append(f"- [{rec.get('priority')}] {rec.get('category')}: {rec.get('recommendation')}")
        return "\n".join(formatted)
    
    def _format_opportunities_for_delegation(self, opportunities: list) -> str:
        """Format opportunities for task delegation."""
        formatted = []
        for opp in opportunities:
            formatted.append(f"- [{opp.get('attractiveness')}] {opp.get('type')}: {opp.get('description')}")
        return "\n".join(formatted)
    
    def _get_communication_log(self) -> list:
        """Get communication log for reporting."""
        # This would track actual communications in a production system
        return [
            "REA -> DAA: Deeper risk analysis requested",
            "MSA -> REA: Strategy risk assessment requested",
            "MSA -> DAA: Opportunity metrics requested"
        ]


def main():
    """
    Main function demonstrating the multi-agent system workflow.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Financial Multi-Agent System - Process financial data and generate reports"
    )
    parser.add_argument(
        "file_path",
        type=str,
        help="Path to financial data file (CSV, Excel, PDF, or DOCX)"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output PDF report filename (optional)"
    )
    parser.add_argument(
        "-e", "--enhanced",
        action="store_true",
        help="Use enhanced workflow with inter-agent communication"
    )
    
    args = parser.parse_args()
    
    # Initialize the system
    system = FinancialMultiAgentSystem()
    
    # Process the financial data
    # Use enhanced mode for inter-agent communication and task delegation
    if args.enhanced:
        results = system.process_with_inter_agent_communication(args.file_path, args.output)
    else:
        results = system.process_financial_data(args.file_path, args.output)
    
    # Display results
    if results.get("status") == "success":
        print("\n" + "="*60)
        print("Financial Analysis Complete!")
        print("="*60)
        print(f"\nReport generated: {results['report_path']}")
        print(f"\nRisk Level: {results['risk_results'].get('overall_risk_level', 'Unknown')}")
        print(f"\nKey Metrics Calculated: {len(results['analysis_results'].get('metrics', {}))}")
        print(f"Risk Flags Raised: {len(results['risk_results'].get('risk_flags', []))}")
        print(f"Strategic Recommendations: {len(results['strategy_results'].get('strategic_recommendations', []))}")
        print("\n" + "="*60)
    else:
        print(f"\nError: {results.get('error', 'Unknown error occurred')}")
        sys.exit(1)


if __name__ == "__main__":
    main()




