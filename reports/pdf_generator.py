"""
PDF Report Generator for Financial Analysis Reports.
Creates professional, formatted PDF reports from agent analysis results.
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from config.settings import REPORTS_DIR, REPORT_TITLE, REPORT_AUTHOR

logger = logging.getLogger(__name__)


class FinancialReportGenerator:
    """
    Generates professional PDF reports from multi-agent financial analysis.
    """
    
    def __init__(self):
        self.reports_dir = REPORTS_DIR
        self.reports_dir.mkdir(exist_ok=True, parents=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for the report."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubHeading',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=8,
            spaceBefore=8,
            fontName='Helvetica-Bold'
        ))
        
        # Body text style
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            leading=14
        ))
        
        # Risk level styles
        self.styles.add(ParagraphStyle(
            name='RiskLow',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#27ae60'),
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskMedium',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#f39c12'),
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskHigh',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#e74c3c'),
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='RiskCritical',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#8b0000'),
            fontName='Helvetica-Bold'
        ))
    
    def generate_report(
        self,
        analysis_results: Dict[str, Any],
        risk_results: Dict[str, Any],
        strategy_results: Dict[str, Any],
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate a comprehensive PDF report from all agent results.
        
        Args:
            analysis_results: Results from Data Analysis Agent
            risk_results: Results from Risk Evaluation Agent
            strategy_results: Results from Market Strategy Agent
            output_filename: Optional custom filename
            
        Returns:
            Path to the generated PDF file
        """
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"financial_report_{timestamp}.pdf"
        
        output_path = self.reports_dir / output_filename
        
        logger.info(f"Generating PDF report: {output_path}")
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build story (content)
        story = []
        
        # Title page
        story.extend(self._create_title_page())
        story.append(PageBreak())
        
        # Table of Contents
        story.extend(self._create_table_of_contents())
        story.append(PageBreak())
        
        # Executive Summary
        story.extend(self._create_executive_summary(analysis_results, risk_results, strategy_results))
        story.append(PageBreak())
        
        # Data Analysis Section
        story.extend(self._create_analysis_section(analysis_results))
        story.append(PageBreak())
        
        # Risk Evaluation Section
        story.extend(self._create_risk_section(risk_results))
        story.append(PageBreak())
        
        # Market Strategy Section
        story.extend(self._create_strategy_section(strategy_results))
        story.append(PageBreak())
        
        # Inter-Agent Communication & Task Delegation
        if strategy_results.get('communication_log') or strategy_results.get('strategy_risk_assessment'):
            story.extend(self._create_communication_section(strategy_results, analysis_results))
            story.append(PageBreak())
        
        # Appendices
        story.extend(self._create_appendices(analysis_results, risk_results, strategy_results))
        
        # Build PDF
        doc.build(story)
        
        logger.info(f"PDF report generated successfully: {output_path}")
        return str(output_path)
    
    def _create_title_page(self) -> List:
        """Create the title page."""
        elements = []
        
        # Title
        elements.append(Spacer(1, 2*inch))
        elements.append(Paragraph(REPORT_TITLE, self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.5*inch))
        
        # Subtitle
        elements.append(Paragraph(
            "Multi-Agent Financial Analysis System",
            self.styles['CustomSubHeading']
        ))
        elements.append(Spacer(1, 1*inch))
        
        # Date
        date_str = datetime.now().strftime("%B %d, %Y")
        elements.append(Paragraph(f"Generated on: {date_str}", self.styles['CustomBody']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Author
        elements.append(Paragraph(f"Prepared by: {REPORT_AUTHOR}", self.styles['CustomBody']))
        
        return elements
    
    def _create_executive_summary(
        self,
        analysis_results: Dict[str, Any],
        risk_results: Dict[str, Any],
        strategy_results: Dict[str, Any]
    ) -> List:
        """Create executive summary section."""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['CustomHeading']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Overall risk level
        risk_level = risk_results.get('overall_risk_level', 'Unknown')
        risk_style = f'Risk{risk_level.capitalize()}' if risk_level != 'Unknown' else 'CustomBody'
        if risk_level == 'Unknown':
            risk_style = 'CustomBody'
        
        elements.append(Paragraph(
            f"<b>Overall Risk Level:</b> {risk_level}",
            self.styles.get(risk_style, self.styles['CustomBody'])
        ))
        elements.append(Spacer(1, 0.1*inch))
        
        # Key metrics summary
        metrics = analysis_results.get('metrics', {})
        if metrics:
            elements.append(Paragraph("<b>Key Financial Metrics:</b>", self.styles['CustomSubHeading']))
            for key, value in list(metrics.items())[:5]:  # Top 5 metrics
                if isinstance(value, float):
                    elements.append(Paragraph(
                        f"• {key.replace('_', ' ').title()}: {value:.2f}",
                        self.styles['CustomBody']
                    ))
        
        elements.append(Spacer(1, 0.1*inch))
        
        # Strategic recommendations summary
        recommendations = strategy_results.get('strategic_recommendations', [])
        if recommendations:
            elements.append(Paragraph("<b>Key Recommendations:</b>", self.styles['CustomSubHeading']))
            for rec in recommendations[:3]:  # Top 3 recommendations
                elements.append(Paragraph(
                    f"• {rec.get('recommendation', 'N/A')}",
                    self.styles['CustomBody']
                ))
        
        return elements
    
    def _create_analysis_section(self, analysis_results: Dict[str, Any]) -> List:
        """Create data analysis section."""
        elements = []
        
        elements.append(Paragraph("Data Analysis", self.styles['CustomHeading']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Insights
        insights = analysis_results.get('insights', 'No insights available.')
        elements.append(Paragraph("<b>Key Findings:</b>", self.styles['CustomSubHeading']))
        # Clean and format insights text
        insights_text = str(insights).replace('\n', '<br/>')
        elements.append(Paragraph(insights_text, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Metrics table
        metrics = analysis_results.get('metrics', {})
        if metrics:
            elements.append(Paragraph("<b>Calculated Metrics:</b>", self.styles['CustomSubHeading']))
            table_data = [["Metric", "Value"]]
            for key, value in metrics.items():
                if isinstance(value, float):
                    table_data.append([key.replace('_', ' ').title(), f"{value:.2f}"])
                else:
                    table_data.append([key.replace('_', ' ').title(), str(value)])
            
            table = Table(table_data, colWidths=[4*inch, 2*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
            ]))
            elements.append(table)
        
        # Visualizations
        viz_paths = analysis_results.get('visualizations', {})
        if viz_paths:
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph("<b>Visualizations:</b>", self.styles['CustomSubHeading']))
            for viz_name, viz_path in viz_paths.items():
                if Path(viz_path).exists():
                    try:
                        img = Image(viz_path, width=5*inch, height=3*inch)
                        elements.append(img)
                        elements.append(Spacer(1, 0.1*inch))
                    except Exception as e:
                        logger.warning(f"Could not add visualization {viz_path}: {e}")
        
        return elements
    
    def _create_risk_section(self, risk_results: Dict[str, Any]) -> List:
        """Create risk evaluation section."""
        elements = []
        
        elements.append(Paragraph("Risk Evaluation", self.styles['CustomHeading']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Risk assessment
        risk_assessment = risk_results.get('risk_assessment', 'No risk assessment available.')
        elements.append(Paragraph("<b>Risk Assessment:</b>", self.styles['CustomSubHeading']))
        assessment_text = str(risk_assessment).replace('\n', '<br/>')
        elements.append(Paragraph(assessment_text, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Risk indicators
        risk_indicators = risk_results.get('risk_indicators', {})
        if risk_indicators:
            elements.append(Paragraph("<b>Risk Indicators:</b>", self.styles['CustomSubHeading']))
            table_data = [["Indicator", "Value"]]
            for key, value in risk_indicators.items():
                if isinstance(value, float):
                    table_data.append([key.replace('_', ' ').title(), f"{value:.2f}"])
                else:
                    table_data.append([key.replace('_', ' ').title(), str(value)])
            
            table = Table(table_data, colWidths=[4*inch, 2*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffe5e5')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(table)
        
        # Risk flags
        risk_flags = risk_results.get('risk_flags', [])
        if risk_flags:
            elements.append(Spacer(1, 0.1*inch))
            elements.append(Paragraph("<b>Risk Flags:</b>", self.styles['CustomSubHeading']))
            for flag in risk_flags:
                severity = flag.get('severity', 'Unknown')
                flag_style = f'Risk{severity}' if severity != 'Unknown' else 'CustomBody'
                elements.append(Paragraph(
                    f"<b>[{severity}]</b> {flag.get('type', 'Unknown')}: {flag.get('description', 'N/A')}",
                    self.styles.get(flag_style, self.styles['CustomBody'])
                ))
                elements.append(Spacer(1, 0.05*inch))
        
        return elements
    
    def _create_strategy_section(self, strategy_results: Dict[str, Any]) -> List:
        """Create market strategy section."""
        elements = []
        
        elements.append(Paragraph("Market Strategy", self.styles['CustomHeading']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Strategy insights
        strategy_insights = strategy_results.get('strategy_insights', 'No strategy insights available.')
        elements.append(Paragraph("<b>Strategic Analysis:</b>", self.styles['CustomSubHeading']))
        insights_text = str(strategy_insights).replace('\n', '<br/>')
        elements.append(Paragraph(insights_text, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Strategic recommendations
        recommendations = strategy_results.get('strategic_recommendations', [])
        if recommendations:
            elements.append(Paragraph("<b>Strategic Recommendations:</b>", self.styles['CustomSubHeading']))
            for rec in recommendations:
                priority = rec.get('priority', 'Medium')
                category = rec.get('category', 'General')
                recommendation = rec.get('recommendation', 'N/A')
                actions = rec.get('actions', [])
                
                elements.append(Paragraph(
                    f"<b>[{priority}] {category}:</b> {recommendation}",
                    self.styles['CustomBody']
                ))
                
                if actions:
                    for action in actions:
                        elements.append(Paragraph(
                            f"  • {action}",
                            self.styles['CustomBody']
                        ))
                
                elements.append(Spacer(1, 0.1*inch))
        
        # Investment opportunities
        opportunities = strategy_results.get('investment_opportunities', [])
        if opportunities:
            elements.append(Paragraph("<b>Investment Opportunities:</b>", self.styles['CustomSubHeading']))
            for opp in opportunities:
                opp_type = opp.get('type', 'Unknown')
                attractiveness = opp.get('attractiveness', 'Medium')
                description = opp.get('description', 'N/A')
                
                elements.append(Paragraph(
                    f"<b>{opp_type} [{attractiveness}]:</b> {description}",
                    self.styles['CustomBody']
                ))
                elements.append(Spacer(1, 0.05*inch))
        
        return elements
    
    def _create_table_of_contents(self) -> List:
        """Create table of contents."""
        elements = []
        
        elements.append(Paragraph("Table of Contents", self.styles['CustomHeading']))
        elements.append(Spacer(1, 0.3*inch))
        
        toc_items = [
            "1. Executive Summary",
            "2. Data Analysis",
            "3. Risk Evaluation",
            "4. Market Strategy",
            "5. Inter-Agent Communication & Task Delegation",
            "6. Appendices"
        ]
        
        for item in toc_items:
            elements.append(Paragraph(item, self.styles['CustomBody']))
            elements.append(Spacer(1, 0.1*inch))
        
        return elements
    
    def _create_communication_section(
        self,
        strategy_results: Dict[str, Any],
        analysis_results: Dict[str, Any]
    ) -> List:
        """Create inter-agent communication and task delegation section."""
        elements = []
        
        elements.append(Paragraph("Inter-Agent Communication & Task Delegation", self.styles['CustomHeading']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Communication Overview
        elements.append(Paragraph(
            "<b>Overview:</b> This analysis employed advanced inter-agent communication and task delegation "
            "to ensure comprehensive and collaborative analysis. Agents worked together, sharing insights "
            "and delegating specialized tasks to optimize the analysis quality.",
            self.styles['CustomBody']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Communication Log
        communication_log = strategy_results.get('communication_log', [])
        if communication_log:
            elements.append(Paragraph("<b>Communication Log:</b>", self.styles['CustomSubHeading']))
            table_data = [["From", "To", "Task"]]
            for comm in communication_log:
                if "->" in comm or "→" in comm:
                    parts = comm.split(":")
                    if len(parts) == 2:
                        agents = parts[0].strip()
                        task = parts[1].strip()
                        # Handle both -> and → arrows
                        if "->" in agents:
                            from_agent, to_agent = agents.split("->")
                            table_data.append([from_agent.strip(), to_agent.strip(), task])
                        elif "→" in agents:
                            from_agent, to_agent = agents.split("→")
                            table_data.append([from_agent.strip(), to_agent.strip(), task])
            
            if len(table_data) > 1:
                table = Table(table_data, colWidths=[1.5*inch, 1.5*inch, 3*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
                ]))
                elements.append(table)
        
        elements.append(Spacer(1, 0.2*inch))
        
        # Delegated Analysis Results
        if analysis_results.get('additional_risk_analysis'):
            elements.append(Paragraph("<b>Delegated Risk Analysis (DAA):</b>", self.styles['CustomSubHeading']))
            analysis_text = str(analysis_results['additional_risk_analysis']).replace('\n', '<br/>')
            elements.append(Paragraph(analysis_text, self.styles['CustomBody']))
            elements.append(Spacer(1, 0.2*inch))
        
        if strategy_results.get('strategy_risk_assessment'):
            elements.append(Paragraph("<b>Strategy Risk Assessment (REA):</b>", self.styles['CustomSubHeading']))
            assessment_text = str(strategy_results['strategy_risk_assessment']).replace('\n', '<br/>')
            elements.append(Paragraph(assessment_text, self.styles['CustomBody']))
            elements.append(Spacer(1, 0.2*inch))
        
        if strategy_results.get('opportunity_metrics'):
            elements.append(Paragraph("<b>Opportunity Metrics Analysis (DAA):</b>", self.styles['CustomSubHeading']))
            metrics_text = str(strategy_results['opportunity_metrics']).replace('\n', '<br/>')
            elements.append(Paragraph(metrics_text, self.styles['CustomBody']))
        
        return elements
    
    def _create_appendices(
        self,
        analysis_results: Dict[str, Any],
        risk_results: Dict[str, Any],
        strategy_results: Dict[str, Any]
    ) -> List:
        """Create comprehensive appendices section."""
        elements = []
        
        elements.append(Paragraph("Appendices", self.styles['CustomHeading']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Appendix A: Complete Metrics
        elements.append(Paragraph("<b>Appendix A: Complete Financial Metrics</b>", self.styles['CustomSubHeading']))
        metrics = analysis_results.get('metrics', {})
        if metrics:
            table_data = [["Metric", "Value", "Category"]]
            for key, value in metrics.items():
                category = self._categorize_metric(key)
                if isinstance(value, float):
                    table_data.append([key.replace('_', ' ').title(), f"{value:.2f}", category])
                else:
                    table_data.append([key.replace('_', ' ').title(), str(value), category])
            
            table = Table(table_data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 9)
            ]))
            elements.append(table)
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Appendix B: Risk Indicators
        elements.append(Paragraph("<b>Appendix B: Complete Risk Indicators</b>", self.styles['CustomSubHeading']))
        risk_indicators = risk_results.get('risk_indicators', {})
        if risk_indicators:
            table_data = [["Indicator", "Value", "Threshold", "Status"]]
            for key, value in risk_indicators.items():
                threshold, status = self._get_risk_threshold(key, value)
                if isinstance(value, float):
                    table_data.append([key.replace('_', ' ').title(), f"{value:.2f}", threshold, status])
                else:
                    table_data.append([key.replace('_', ' ').title(), str(value), threshold, status])
            
            if len(table_data) > 1:
                table = Table(table_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffe5e5')),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 9)
                ]))
                elements.append(table)
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Appendix C: Data Summary
        elements.append(Paragraph("<b>Appendix C: Data Analysis Summary</b>", self.styles['CustomSubHeading']))
        summary = analysis_results.get('summary', 'No summary available.')
        summary_text = str(summary).replace('\n', '<br/>')
        elements.append(Paragraph(summary_text, self.styles['CustomBody']))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Appendix D: Methodology
        elements.append(Paragraph("<b>Appendix D: Methodology</b>", self.styles['CustomSubHeading']))
        methodology_text = """
        This analysis was conducted using a multi-agent system with three specialized agents:
        <br/><br/>
        <b>Data Analysis Agent (DAA):</b> Performs data cleaning, metric calculation, and trend identification.
        <br/><br/>
        <b>Risk Evaluation Agent (REA):</b> Assesses financial risks, calculates risk indicators, and performs stress testing.
        <br/><br/>
        <b>Market Strategy Agent (MSA):</b> Develops strategic recommendations and evaluates investment opportunities.
        <br/><br/>
        Agents communicate and delegate tasks to ensure comprehensive analysis. See Section 5 for details on inter-agent communication.
        """
        elements.append(Paragraph(methodology_text, self.styles['CustomBody']))
        
        return elements
    
    def _categorize_metric(self, metric_name: str) -> str:
        """Categorize a metric."""
        name_lower = metric_name.lower()
        if 'revenue' in name_lower or 'sales' in name_lower:
            return "Revenue"
        elif 'profit' in name_lower or 'margin' in name_lower:
            return "Profitability"
        elif 'debt' in name_lower or 'equity' in name_lower or 'ratio' in name_lower:
            return "Financial Structure"
        elif 'growth' in name_lower:
            return "Growth"
        else:
            return "Other"
    
    def _get_risk_threshold(self, indicator_name: str, value: float) -> tuple:
        """Get risk threshold and status for an indicator."""
        name_lower = indicator_name.lower()
        if 'debt_to_equity' in name_lower:
            if value > 2.0:
                return ("> 2.0", "High Risk")
            elif value > 1.0:
                return ("> 1.0", "Moderate Risk")
            else:
                return ("< 1.0", "Low Risk")
        elif 'current_ratio' in name_lower:
            if value < 1.0:
                return ("< 1.0", "High Risk")
            elif value < 1.5:
                return ("< 1.5", "Moderate Risk")
            else:
                return ("> 1.5", "Low Risk")
        else:
            return ("N/A", "N/A")


def generate_financial_report(
    analysis_results: Dict[str, Any],
    risk_results: Dict[str, Any],
    strategy_results: Dict[str, Any],
    output_filename: Optional[str] = None
) -> str:
    """
    Convenience function to generate a financial report.
    
    Args:
        analysis_results: Results from Data Analysis Agent
        risk_results: Results from Risk Evaluation Agent
        strategy_results: Results from Market Strategy Agent
        output_filename: Optional custom filename
        
    Returns:
        Path to the generated PDF file
    """
    generator = FinancialReportGenerator()
    return generator.generate_report(analysis_results, risk_results, strategy_results, output_filename)




