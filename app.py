"""
Streamlit Web Interface for Financial Multi-Agent System
Upload financial data files and generate analysis reports.
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import tempfile
import os
import sys
from datetime import datetime
import logging

# Configure page
st.set_page_config(
    page_title="Financial Multi-Agent System",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Suppress some logging for cleaner UI
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("transformers").setLevel(logging.WARNING)
logging.getLogger("torch").setLevel(logging.WARNING)

# Import the system
sys.path.insert(0, str(Path(__file__).parent))
# Lazy import - only import when actually needed
try:
    from main import FinancialMultiAgentSystem
except Exception as e:
    st.error(f"Error importing system: {e}")
    FinancialMultiAgentSystem = None

# Initialize session state
if 'system' not in st.session_state:
    st.session_state.system = None
if 'results' not in st.session_state:
    st.session_state.results = None
if 'report_path' not in st.session_state:
    st.session_state.report_path = None

# Title and description
st.title("Financial Multi-Agent Analysis System")
st.markdown("""
Upload your financial data file (CSV, Excel, PDF, or Word) and get comprehensive analysis including:
- **Data Analysis**: Key metrics, trends, and insights
- **Risk Evaluation**: Risk assessment and flags
- **Market Strategy**: Strategic recommendations
""")

# Sidebar for configuration
with st.sidebar:
    st.header("Configuration")
    
    workflow_type = st.radio(
        "Workflow Type",
        ["Standard", "Enhanced (Inter-Agent Communication & Task Delegation)"],
        index=1,  # Default to enhanced
        help="Enhanced mode includes inter-agent communication, task delegation, and iterative refinement"
    )
    
    custom_output_name = st.text_input(
        "Custom Report Name (Optional)",
        placeholder="my_financial_report",
        help="Leave empty for auto-generated name"
    )
    
    st.markdown("---")
    st.markdown("### Supported Formats")
    st.markdown("- CSV (`.csv`)")
    st.markdown("- Excel (`.xlsx`, `.xls`)")
    st.markdown("- PDF (`.pdf`)")
    st.markdown("- Word (`.docx`)")

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("Upload Financial Data")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['csv', 'xlsx', 'xls', 'pdf', 'docx'],
        help="Upload your financial data file"
    )
    
    if uploaded_file is not None:
        # Show file info
        file_details = {
            "Filename": uploaded_file.name,
            "FileType": uploaded_file.type,
            "FileSize": f"{uploaded_file.size / 1024:.2f} KB"
        }
        
        st.success(f"File uploaded: {uploaded_file.name}")
        
        with st.expander("File Details"):
            st.json(file_details)
        
        # Preview CSV/Excel files
        if uploaded_file.name.endswith(('.csv', '.xlsx', '.xls')):
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                st.subheader("Data Preview")
                st.dataframe(df.head(10), use_container_width=True)
                st.caption(f"Total rows: {len(df)}, Columns: {len(df.columns)}")
            except Exception as e:
                st.warning(f"Could not preview file: {e}")

with col2:
    st.header("Actions")
    
    if uploaded_file is not None:
        if st.button("Run Analysis", type="primary", use_container_width=True):
            with st.spinner("Processing... This may take a moment."):
                try:
                    # Save uploaded file to temporary location
                    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    try:
                        # Initialize system if not already done
                        if st.session_state.system is None:
                            if FinancialMultiAgentSystem is None:
                                st.error("System not available. Please check the error messages above.")
                                st.stop()
                            st.session_state.system = FinancialMultiAgentSystem()
                        
                        # Determine workflow
                        use_enhanced = workflow_type == "Enhanced (Inter-Agent Communication)"
                        output_name = custom_output_name if custom_output_name else None
                        
                        # Run analysis
                        if use_enhanced:
                            results = st.session_state.system.process_with_inter_agent_communication(
                                tmp_path, output_name
                            )
                        else:
                            results = st.session_state.system.process_financial_data(
                                tmp_path, output_name
                            )
                        
                        # Store results
                        st.session_state.results = results
                        st.session_state.report_path = results.get('report_path')
                        
                        st.success("Analysis Complete!")
                        
                    finally:
                        # Clean up temp file
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)
                    
                except Exception as e:
                    st.error(f"Error during analysis: {str(e)}")
                    st.exception(e)
    else:
        st.info("Upload a file to begin analysis")

# Display results if available
if st.session_state.results and st.session_state.results.get('status') == 'success':
    st.markdown("---")
    st.header("Analysis Results")
    
    results = st.session_state.results
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Risk Level", results['risk_results'].get('overall_risk_level', 'Unknown'))
    
    with col2:
        metrics_count = len(results['analysis_results'].get('metrics', {}))
        st.metric("Metrics Calculated", metrics_count)
    
    with col3:
        risk_flags = len(results['risk_results'].get('risk_flags', []))
        st.metric("Risk Flags", risk_flags)
    
    with col4:
        recommendations = len(results['strategy_results'].get('strategic_recommendations', []))
        st.metric("Recommendations", recommendations)
    
    # Tabs for detailed results
    tab1, tab2, tab3, tab4 = st.tabs(["Data Analysis", "Risk Evaluation", "Market Strategy", "Report"])
    
    with tab1:
        st.subheader("Data Analysis Results")
        
        # Metrics
        if results['analysis_results'].get('metrics'):
            st.markdown("### Key Metrics")
            metrics_df = pd.DataFrame([
                {"Metric": k, "Value": f"{v:.2f}" if isinstance(v, float) else str(v)}
                for k, v in results['analysis_results']['metrics'].items()
            ])
            st.dataframe(metrics_df, use_container_width=True, hide_index=True)
        
        # Trends
        if results['analysis_results'].get('trends'):
            st.markdown("### Identified Trends")
            trends_df = pd.DataFrame([
                {"Column": k, "Trend": v}
                for k, v in results['analysis_results']['trends'].items()
            ])
            st.dataframe(trends_df, use_container_width=True, hide_index=True)
        
        # Insights
        if results['analysis_results'].get('insights'):
            st.markdown("### AI-Generated Insights")
            st.info(results['analysis_results']['insights'])
    
    with tab2:
        st.subheader("Risk Evaluation Results")
        
        # Risk indicators
        if results['risk_results'].get('risk_indicators'):
            st.markdown("### Risk Indicators")
            risk_df = pd.DataFrame([
                {"Indicator": k, "Value": f"{v:.2f}" if isinstance(v, float) else str(v)}
                for k, v in results['risk_results']['risk_indicators'].items()
            ])
            st.dataframe(risk_df, use_container_width=True, hide_index=True)
        
        # Risk flags
        if results['risk_results'].get('risk_flags'):
            st.markdown("### Risk Flags")
            for flag in results['risk_results']['risk_flags']:
                severity_color = {
                    'High': '🔴',
                    'Medium': '🟡',
                    'Low': '🟢',
                    'Critical': '🔴'
                }.get(flag.get('severity', 'Unknown'), '⚪')
                
                st.markdown(f"""
                {severity_color} **{flag.get('type', 'Unknown')}** - {flag.get('severity', 'Unknown')}
                - {flag.get('description', 'No description')}
                """)
        else:
            st.success("No significant risk flags identified")
        
        # Risk assessment
        if results['risk_results'].get('risk_assessment'):
            st.markdown("### Risk Assessment")
            st.info(results['risk_results']['risk_assessment'])
    
    with tab3:
        st.subheader("Market Strategy Recommendations")
        
        # Strategic recommendations
        if results['strategy_results'].get('strategic_recommendations'):
            st.markdown("### Strategic Recommendations")
            for i, rec in enumerate(results['strategy_results']['strategic_recommendations'], 1):
                with st.expander(f"Recommendation {i}: {rec.get('recommendation', 'N/A')}"):
                    st.write(f"**Priority:** {rec.get('priority', 'N/A')}")
                    st.write(f"**Category:** {rec.get('category', 'N/A')}")
                    if rec.get('actions'):
                        st.write("**Actions:**")
                        for action in rec.get('actions', []):
                            st.write(f"- {action}")
        else:
            st.info("No specific recommendations generated")
        
        # Strategy insights
        if results['strategy_results'].get('strategy_insights'):
            st.markdown("### Strategy Insights")
            st.info(results['strategy_results']['strategy_insights'])
    
    with tab4:
        st.subheader("Generated Report")
        
        if st.session_state.report_path and os.path.exists(st.session_state.report_path):
            st.success(f"Report generated successfully!")
            st.info(f"**Location:** `{st.session_state.report_path}`")
            
            # Download button
            with open(st.session_state.report_path, "rb") as pdf_file:
                st.download_button(
                    label="Download PDF Report",
                    data=pdf_file,
                    file_name=Path(st.session_state.report_path).name,
                    mime="application/pdf",
                    use_container_width=True
                )
        else:
            st.warning("Report file not found")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>Financial Multi-Agent System | Powered by Agno Framework</p>
    <p>Using open-source local models - No API keys required</p>
</div>
""", unsafe_allow_html=True)

