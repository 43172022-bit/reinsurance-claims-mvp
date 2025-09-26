"""
Streamlit dashboard - minima    # Sidebar fo     # Sidebar for n    # Sidebar for n           # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Select Page", [
        "📁 Document Upload & Processing",
        "✅ Valid Claims",
        "❌ Invalid Claims",
        "🎯 Claims to be Serviced",
        "📧 Outgoing Emails"
    ])
    
    if page == "📁 Document Upload & Processing":
        document_upload_page()
    elif page == "✅ Valid Claims":
        valid_claims_page()
    elif page == "❌ Invalid Claims":
        invalid_claims_page()
    elif page == "🎯 Claims to be Serviced":
        claims_to_service_page()
    elif page == "📧 Outgoing Emails":
        outgoing_emails_page()bar.selectbox("Select Page", [
        "📁 Document Upload & Processing",
        "✅ Valid Claims",
        "❌ Invalid Claims",
        "🎯 Claims to be Serviced",
        "📧 Outgoing Emails"
    ])age == "📁 Document Upload & Processing":
        document_upload_page()
    elif page == "✅ Valid Claims":
        valid_claims_page()
    elif page == "❌ Invalid Claims":
        invalid_claims_page()
    elif page == "🎯 Claims to be Serviced":
        claims_to_service_page()
    elif page == "📧 Outgoing Emails":
        outgoing_emails_page()ion
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Select Page", [
        "📁 Document Upload & Processing",
        "✅ Valid Claims",
        "❌ Invalid Claims",
        "🎯 Claims to be Serviced",
        "📧 Outgoing Emails"
    ])
    
    if page == "📁 Document Upload & Processing":
        document_upload_page()
    elif page == "✅ Valid Claims":    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Select Page", [
        "📁 Document Upload & Processing",
        "✅ Valid Claims",
        "❌ Invalid Claims",
        "🎯 Claims to be Serviced",
        "📧 Outgoing Emails"
    ])
    
    if page == "📁 Document Upload & Processing":
        document_upload_page()
    elif page == "✅ Valid Claims":
        valid_claims_page()
    elif page == "❌ Invalid Claims":
        invalid_claims_page()
    elif page == "🎯 Claims to be Serviced":
        claims_to_service_page()
    elif page == "📧 Outgoing Emails":
        outgoing_emails_page()"📁 Document Upload & Processing":
        document_upload_page()
    elif page == "✅ Valid Claims":
        valid_claims_page()
    elif page == "❌ Invalid Claims":
        invalid_claims_page()
    elif page == "🎯 Claims to be Serviced":
        claims_to_service_page()
    elif page == "📧 Outgoing Emails":
        outgoing_emails_page()gation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Select Page", [
        "📁 Document Upload & Processing",
        "✅ Valid Claims",
        "❌ Invalid Claims",
        "🎯 Claims to be Serviced",
        "📧 Outgoing Emails"
    ])I for demo
"""
import streamlit as st
import pandas as pd
import json
import tempfile
from pathlib import Path
import sys
import os
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__)))

from ingest import DocumentIngestor
from pipeline import AutomaticPipelineProcessor


def main():
    st.set_page_config(
        page_title="Reinsurance Claims MVP",
        page_icon="📋",
        layout="wide"
    )
    
    st.title("🏢 Reinsurance Claims Processing MVP")
    st.markdown("**Multi-source document ingestion, harmonization, deduplication & validation**")
    
    # Initialize session state
    if 'pipeline_processor' not in st.session_state:
        st.session_state.pipeline_processor = AutomaticPipelineProcessor()
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Select Page", [
        "� Document Upload & Processing",
        "✅ Valid Claims",
        "❌ Invalid Claims"
    ])
    
    if page == "� Document Upload & Processing":
        document_upload_page()
    elif page == "✅ Valid Claims":
        valid_claims_page()
    elif page == "❌ Invalid Claims":
        invalid_claims_page()



def display_processing_results(results):
    """Display pipeline processing results"""
    st.subheader("🔍 Processing Results")
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📄 Documents Processed", len(results['processed_documents']))
    with col2:
        st.metric("✅ Valid Claims", len(results['valid_claims']))
    with col3:
        st.metric("❌ Invalid Claims", len(results['invalid_claims']))
    with col4:
        st.metric("🔄 Duplicate Claims", len(results['duplicate_claims']))
    
    # Detailed results with Gemini AI Reports
    if results['valid_claims']:
        st.subheader("✅ Valid Claims (Awaiting Approval)")
        for claim in results['valid_claims']:
            with st.expander(f"✅ {claim.get('claim_key', 'Unknown')}"):
                tab1, tab2, tab3 = st.tabs(["📊 Summary", "🤖 AI Analysis", "📄 Full Report"])
                
                with tab1:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.json({
                            'Policy Numbers': claim.get('policy_numbers', []),
                            'Claim IDs': claim.get('claim_ids', []),
                            'Insured': claim.get('insured_name'),
                            'Amount': claim.get('amount'),
                            'Currency': claim.get('currency')
                        })
                    with col2:
                        validation = claim.get('validation_result', {})
                        st.success(f"✅ Validation Score: {validation.get('confidence', 0):.1f}%")
                        if validation.get('warnings'):
                            st.warning(f"⚠️ {len(validation['warnings'])} warnings")
                
                with tab2:
                    # Check multiple possible locations for Gemini analysis
                    gemini_analysis = claim.get('gemini_analysis', {})
                    validation_result = claim.get('validation_result', {})
                    
                    # Also check if it's nested in validation_result
                    if not gemini_analysis and validation_result:
                        gemini_analysis = validation_result.get('gemini_analysis', {})
                    
                    # Display Gemini analysis if available
                    if gemini_analysis:
                        st.success(f"🎯 Recommendation: {gemini_analysis.get('recommendation', 'N/A')}")
                        st.info(f"🔍 Confidence: {gemini_analysis.get('confidence_score', 0)}%")
                        
                        if gemini_analysis.get('summary'):
                            st.write("**📝 Summary:**")
                            st.write(gemini_analysis['summary'])
                        
                        if gemini_analysis.get('detailed_analysis'):
                            st.write("**🔍 Detailed Analysis:**")
                            st.write(gemini_analysis['detailed_analysis'])
                        
                        if gemini_analysis.get('issues'):
                            st.write("**⚠️ Issues Identified:**")
                            for issue in gemini_analysis['issues']:
                                st.warning(f"• {issue}")
                        
                        if gemini_analysis.get('consistency_issues'):
                            st.write("**🔄 Consistency Issues:**")
                            for issue in gemini_analysis['consistency_issues']:
                                st.error(f"• {issue}")
                                
                        # Show severity
                        severity = gemini_analysis.get('severity', 'medium')
                        severity_color = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}.get(severity, '🟡')
                        st.write(f"**Risk Level:** {severity_color} {severity.upper()}")
                        # Show document claims identified if available
                        if gemini_analysis.get('document_claims_identified'):
                            st.write("**📋 Claims Identified in Documents:**")
                            for claim_detail in gemini_analysis['document_claims_identified']:
                                st.info(f"• {claim_detail}")
                        
                        # Show key document findings
                        if gemini_analysis.get('key_document_findings'):
                            st.write("**🔍 Key Document Findings:**")
                            for finding in gemini_analysis['key_document_findings']:
                                st.write(f"• {finding}")
                    else:
                        st.info("🤖 Gemini AI analysis not available for this claim")
                        st.write("This may be due to:")
                        st.write("• API rate limiting or temporary service unavailability")
                        st.write("• Insufficient document content for analysis")
                        st.write("• Processing errors during validation")
                
                with tab3:
                    # Generate and display comprehensive report
                    if st.button(f"📄 Generate Full Report", key=f"report_{claim.get('claim_key', '')}"):
                        with st.spinner("Generating comprehensive report..."):
                            from validate import ClaimValidator
                            validator = ClaimValidator()
                            report = validator.generate_claim_report(claim)
                            st.text_area("Comprehensive Analysis Report", report, height=400)
                            
                            # Offer download
                            st.download_button(
                                label="💾 Download Report",
                                data=report,
                                file_name=f"claim_report_{claim.get('claim_key', 'unknown')}.txt",
                                mime="text/plain"
                            )
    
    if results['invalid_claims']:
        st.subheader("❌ Invalid Claims (Awaiting Review)")
        for claim in results['invalid_claims']:
            with st.expander(f"❌ {claim.get('claim_key', 'Unknown')}"):
                tab1, tab2, tab3 = st.tabs(["📊 Summary", "🤖 AI Analysis", "📄 Full Report"])
                
                with tab1:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.json({
                            'Policy Numbers': claim.get('policy_numbers', []),
                            'Claim IDs': claim.get('claim_ids', []),
                            'Insured': claim.get('insured_name')
                        })
                    with col2:
                        validation = claim.get('validation_result', {})
                        st.error(f"❌ Validation Failed")
                        for error in validation.get('errors', [])[:3]:
                            st.error(f"• {error}")
                
                with tab2:
                    # Check multiple possible locations for Gemini analysis
                    gemini_analysis = claim.get('gemini_analysis', {})
                    validation_result = claim.get('validation_result', {})
                    
                    # Also check if it's nested in validation_result
                    if not gemini_analysis and validation_result:
                        gemini_analysis = validation_result.get('gemini_analysis', {})
                    
                    # Display Gemini analysis for invalid claims
                    if gemini_analysis:
                        st.error(f"🎯 Recommendation: {gemini_analysis.get('recommendation', 'N/A')}")
                        st.info(f"🔍 Confidence: {gemini_analysis.get('confidence_score', 0)}%")
                        
                        if gemini_analysis.get('summary'):
                            st.write("**📝 Summary:**")
                            st.write(gemini_analysis['summary'])
                        
                        if gemini_analysis.get('detailed_analysis'):
                            st.write("**🔍 Detailed Analysis:**")
                            st.write(gemini_analysis['detailed_analysis'])
                        
                        if gemini_analysis.get('red_flags'):
                            st.write("**🚩 Red Flags:**")
                            for flag in gemini_analysis['red_flags']:
                                st.error(f"• {flag}")
                        
                        if gemini_analysis.get('exclusions_found'):
                            st.write("**🚫 Exclusions:**")
                            for exclusion in gemini_analysis['exclusions_found']:
                                st.warning(f"• {exclusion}")
                        
                        if gemini_analysis.get('issues'):
                            st.write("**⚠️ Issues Identified:**")
                            for issue in gemini_analysis['issues']:
                                st.warning(f"• {issue}")
                                
                        # Show severity
                        severity = gemini_analysis.get('severity', 'medium')
                        severity_color = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}.get(severity, '🔴')
                        st.write(f"**Risk Level:** {severity_color} {severity.upper()}")
                        
                        # Show document claims identified if available
                        if gemini_analysis.get('document_claims_identified'):
                            st.write("**📋 Claims Identified in Documents:**")
                            for claim_detail in gemini_analysis['document_claims_identified']:
                                st.info(f"• {claim_detail}")
                        
                        # Show key document findings
                        if gemini_analysis.get('key_document_findings'):
                            st.write("**🔍 Key Document Findings:**")
                            for finding in gemini_analysis['key_document_findings']:
                                st.write(f"• {finding}")
                    else:
                        st.info("🤖 Gemini AI analysis not available for this claim")
                        st.write("This may be due to:")
                        st.write("• API rate limiting or temporary service unavailability")
                        st.write("• Insufficient document content for analysis") 
                        st.write("• Processing errors during validation")
                
                with tab3:
                    # Generate and display comprehensive report for invalid claims
                    if st.button(f"📄 Generate Analysis Report", key=f"report_invalid_{claim.get('claim_key', '')}"):
                        with st.spinner("Generating detailed analysis report..."):
                            from validate import ClaimValidator
                            validator = ClaimValidator()
                            report = validator.generate_claim_report(claim)
                            st.text_area("Detailed Analysis Report", report, height=400)
                            
                            # Offer download
                            st.download_button(
                                label="💾 Download Report",
                                data=report,
                                file_name=f"claim_analysis_{claim.get('claim_key', 'unknown')}.txt",
                                mime="text/plain"
                            )
    
    if results['duplicate_claims']:
        st.subheader("🔄 Duplicate Claims (Rejected)")
        for dup in results['duplicate_claims']:
            with st.expander(f"🔄 {dup['claim_id']} - {dup['reason']}"):
                st.warning(f"Reason: {dup['reason']}")
                if dup.get('details'):
                    for detail in dup['details'][:2]:
                        st.info(f"Match: {detail.get('match_reason', 'Unknown')}")
    
    if results['processing_errors']:
        st.subheader("⚠️ Processing Errors")
        for error in results['processing_errors']:
            st.error(error)


def document_upload_page():
    st.header("📁 Document Upload & Processing")
    st.markdown("**Upload documents and automatically process through the complete pipeline**")
    
    # File uploader
    st.subheader("Upload Claim Documents")
    uploaded_files = st.file_uploader(
        "Choose files (PDF, CSV, XLSX, JSON, TXT, DOCX, EML)",
        type=['pdf', 'csv', 'xlsx', 'json', 'txt', 'docx', 'eml'],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        st.subheader("📄 Uploaded Files")
        for file in uploaded_files:
            with st.expander(f"📄 {file.name} ({file.size} bytes)"):
                st.write(f"**File Type:** {file.type}")
                if file.type == "text/plain" or file.name.endswith(('.txt', '.eml')):
                    content = file.getvalue().decode('utf-8')
                    st.text_area("Content Preview", content[:1000] + "..." if len(content) > 1000 else content, height=200)
        
        if st.button("🚀 Process Uploaded Files"):
            process_uploaded_files(uploaded_files)



def process_uploaded_files(uploaded_files):
    """Process uploaded files including emails through full pipeline with database storage"""
    try:
        import tempfile
        import os
        
        # Save uploaded files temporarily
        temp_files = []
        for uploaded_file in uploaded_files:
            with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{uploaded_file.name}") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                temp_files.append(tmp_file.name)
        
        st.success(f"✅ Saved {len(temp_files)} files for processing")
        
        # Process through automatic pipeline (includes database storage)
        with st.spinner("Processing uploaded files through full pipeline..."):
            processor = st.session_state.pipeline_processor
            results = processor.process_uploaded_files(temp_files)
        
        # Display processing results with database storage confirmation
        if results:
            st.success("✅ Files processed successfully and stored in database!")
            display_processing_results(results)
            
            # Show database storage summary - fix data structure handling
            valid_count = len(results.get('valid_claims', []))
            invalid_count = len(results.get('invalid_claims', []))
            duplicate_count = len(results.get('duplicate_claims', []))
            
            col1, col2 = st.columns(2)
            with col1:
                if valid_count > 0:
                    st.success(f"✅ {valid_count} claims stored in Valid Claims database")
            with col2:
                if invalid_count > 0:
                    st.error(f"❌ {invalid_count} claims stored in Invalid Claims database")
            
            if duplicate_count > 0:
                st.warning(f"⚠️ {duplicate_count} duplicate claims rejected")
            
            # Provide navigation links
            st.info("💡 **Tip**: You can now view these claims in the '✅ Valid Claims' or '❌ Invalid Claims' sections from the navigation menu!")
        else:
            st.warning("⚠️ No claims were extracted from the uploaded files")
        
        # Cleanup temporary files
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
        
    except Exception as e:
        st.error(f"❌ Error processing uploaded files: {str(e)}")
        import traceback
        st.code(traceback.format_exc())
        
        # Cleanup temporary files on error
        try:
            for temp_file in temp_files:
                os.unlink(temp_file)
        except:
            pass


def valid_claims_page():
    """Display all valid claims with approve and reclassify options"""
    st.header("✅ Valid Claims Database")
    st.markdown("**All validated claims awaiting approval**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        # Get valid claims from database
        valid_claims = processor.get_valid_claims()
        
        if not valid_claims:
            st.info("No valid claims found in database")
            return
        
        st.success(f"Found {len(valid_claims)} valid claims")
        
        # Display each claim with action buttons
        for i, claim in enumerate(valid_claims):
            with st.expander(f"✅ {claim['claim_id']} - {claim['insured_name'] or 'Unknown'}", expanded=False):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    # Claim summary
                    st.write(f"**Insured:** {claim['insured_name'] or 'Unknown'}")
                    if claim['claim_amount']:
                        st.write(f"**Amount:** {claim['currency']} {claim['claim_amount']:,.2f}")
                    st.write(f"**Date of Loss:** {claim['date_of_loss'] or 'N/A'}")
                    st.write(f"**Confidence:** {claim['confidence_score']}%" if claim['confidence_score'] else 'N/A')
                    
                    # Show validation issues if any
                    if claim.get('validation_issues'):
                        st.warning("⚠️ Minor issues noted:")
                        st.write(claim['validation_issues'])
                
                with col2:
                    st.write("**Actions:**")
                    
                    # Approve button for valid claims
                    if st.button(f"✅ Approve for Service", key=f"approve_valid_{claim['claim_id']}", 
                                type="primary", use_container_width=True):
                        if processor.approve_valid_claim(claim['claim_id']):
                            st.success(f"✅ Claim {claim['claim_id']} approved for service!")
                            st.rerun()
                        else:
                            st.error("Failed to approve claim")
                    
                    # Reclassify to invalid button
                    if st.button(f"❌ Mark as Invalid", key=f"reclassify_invalid_{claim['claim_id']}", 
                                use_container_width=True):
                        if processor.reclassify_claim(claim['claim_id'], 'invalid', 
                                                    "Reclassified by supervisor"):
                            st.success(f"Claim {claim['claim_id']} reclassified as invalid!")
                            st.rerun()
                        else:
                            st.error("Failed to reclassify claim")
                
                # Show detailed analysis in additional tabs
                tab1, tab2 = st.tabs(["🔍 Details", "🤖 AI Analysis"])
                
                with tab1:
                    # Show basic claim data
                    if claim.get('policy_numbers'):
                        st.write(f"**Policy Numbers:** {', '.join(claim['policy_numbers'])}")
                    if claim.get('claim_ids'):
                        st.write(f"**Claim IDs:** {', '.join(claim['claim_ids'])}")
                    st.write(f"**Processed:** {claim['processed_date'][:19] if claim['processed_date'] else 'N/A'}")
                
                with tab2:
                    # Show Gemini analysis if available
                    gemini_analysis = claim.get('gemini_analysis', {})
                    if gemini_analysis:
                        if gemini_analysis.get('summary'):
                            st.write("**📝 AI Summary:**")
                            st.write(gemini_analysis['summary'])
                        
                        if gemini_analysis.get('recommendation'):
                            st.success(f"🎯 AI Recommendation: {gemini_analysis['recommendation']}")
                        
                        if gemini_analysis.get('confidence_score'):
                            st.info(f"🔍 AI Confidence: {gemini_analysis['confidence_score']}%")
                    else:
                        st.info("No AI analysis available")
        
    except Exception as e:
        st.error(f"Error loading valid claims: {str(e)}")
        import traceback
        st.code(traceback.format_exc())


def invalid_claims_page():
    """Display all invalid claims with approve and reclassify options"""
    st.header("❌ Invalid Claims Database")
    st.markdown("**All rejected claims requiring review**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        # Get invalid claims from database
        invalid_claims = processor.get_invalid_claims()
        
        if not invalid_claims:
            st.info("No invalid claims found in database")
            return
        
        st.error(f"Found {len(invalid_claims)} invalid claims")
        
        # Display each claim with action buttons
        for i, claim in enumerate(invalid_claims):
            with st.expander(f"❌ {claim['claim_id']} - {claim['insured_name'] or 'Unknown'}", expanded=False):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    # Claim summary
                    st.write(f"**Insured:** {claim['insured_name'] or 'Unknown'}")
                    if claim['claim_amount']:
                        st.write(f"**Amount:** {claim['currency']} {claim['claim_amount']:,.2f}")
                    st.write(f"**Date of Loss:** {claim['date_of_loss'] or 'N/A'}")
                    
                    # Show validation issues
                    if claim.get('validation_issues'):
                        st.error("❌ Issues Found:")
                        st.write(claim['validation_issues'])
                    
                    # Show severity
                    severity = claim.get('severity', 'unknown')
                    severity_colors = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}
                    st.write(f"**Severity:** {severity_colors.get(severity, '⚪')} {severity.upper()}")
                
                with col2:
                    st.write("**Actions:**")
                    
                    # Approve button for invalid claims (generates rejection email)
                    if st.button(f"📧 Approve Rejection", key=f"approve_invalid_{claim['claim_id']}", 
                                type="primary", use_container_width=True):
                        if processor.approve_invalid_claim(claim['claim_id']):
                            st.success(f"✅ Rejection approved - email draft created!")
                            st.rerun()
                        else:
                            st.error("Failed to approve rejection")
                    
                    # Reclassify to valid button
                    if st.button(f"✅ Mark as Valid", key=f"reclassify_valid_{claim['claim_id']}", 
                                use_container_width=True):
                        if processor.reclassify_claim(claim['claim_id'], 'valid', 
                                                    "Reclassified by supervisor"):
                            st.success(f"Claim {claim['claim_id']} reclassified as valid!")
                            st.rerun()
                        else:
                            st.error("Failed to reclassify claim")
                
                # Show detailed analysis in additional tabs
                tab1, tab2 = st.tabs(["🔍 Details", "🤖 AI Analysis"])
                
                with tab1:
                    # Show basic claim data
                    if claim.get('policy_numbers'):
                        st.write(f"**Policy Numbers:** {', '.join(claim['policy_numbers'])}")
                    if claim.get('claim_ids'):
                        st.write(f"**Claim IDs:** {', '.join(claim['claim_ids'])}")
                    st.write(f"**Processed:** {claim['processed_date'][:19] if claim['processed_date'] else 'N/A'}")
                    
                    # Show recommendation
                    recommendation = claim.get('recommendation', 'INVESTIGATE')
                    st.write(f"**AI Recommendation:** {recommendation}")
                
                with tab2:
                    # Show Gemini analysis if available
                    gemini_analysis = claim.get('gemini_analysis', {})
                    if gemini_analysis:
                        if gemini_analysis.get('summary'):
                            st.write("**📝 AI Summary:**")
                            st.write(gemini_analysis['summary'])
                        
                        if gemini_analysis.get('recommendation'):
                            st.error(f"🎯 AI Recommendation: {gemini_analysis['recommendation']}")
                        
                        if gemini_analysis.get('confidence_score'):
                            st.info(f"🔍 AI Confidence: {gemini_analysis['confidence_score']}%")
                        
                        if gemini_analysis.get('issues'):
                            st.write("**⚠️ Specific Issues:**")
                            for issue in gemini_analysis['issues']:
                                st.warning(f"• {issue}")
                    else:
                        st.info("No AI analysis available")
        
    except Exception as e:
        st.error(f"Error loading invalid claims: {str(e)}")
        import traceback
        st.code(traceback.format_exc())


def display_claim_details(claim_id):
    """Display detailed information for a specific claim"""
    processor = st.session_state.pipeline_processor
    
    try:
        claim = processor.get_claim_details(claim_id)
        
        if not claim:
            st.error(f"Claim {claim_id} not found")
            return
        
        st.subheader(f"📋 Claim Details: {claim_id}")
        
        # Create tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Summary", "🤖 AI Analysis", "📄 Documents", "🔍 Full Data"])
        
        with tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Basic Information:**")
                st.write(f"**Insured:** {claim.get('insured_name', 'N/A')}")
                st.write(f"**Amount:** {claim.get('currency', 'USD')} {claim.get('claim_amount', 0):,.2f}")
                st.write(f"**Date of Loss:** {claim.get('date_of_loss', 'N/A')}")
                st.write(f"**Coverage:** {claim.get('coverage_class', 'N/A')}")
                st.write(f"**Country:** {claim.get('country', 'N/A')}")
            
            with col2:
                st.write("**Validation Status:**")
                status = claim.get('validation_status', 'unknown')
                if status == 'valid':
                    st.success(f"✅ Status: {status.upper()}")
                else:
                    st.error(f"❌ Status: {status.upper()}")
                
                st.write(f"**Recommendation:** {claim.get('recommendation', 'N/A')}")
                st.write(f"**Confidence:** {claim.get('confidence_score', 0)}%")
                st.write(f"**Issues Count:** {claim.get('issues_count', 0)}")
                st.write(f"**Severity:** {claim.get('severity', 'N/A')}")
        
        with tab2:
            # Display Gemini AI analysis
            gemini_analysis = claim.get('gemini_analysis', {})
            if gemini_analysis:
                recommendation = gemini_analysis.get('recommendation', 'N/A')
                if recommendation == 'APPROVE':
                    st.success(f"🎯 Recommendation: {recommendation}")
                elif recommendation == 'REJECT':
                    st.error(f"🎯 Recommendation: {recommendation}")
                else:
                    st.warning(f"🎯 Recommendation: {recommendation}")
                
                st.info(f"🔍 Confidence: {gemini_analysis.get('confidence_score', 0)}%")
                
                if gemini_analysis.get('detailed_analysis'):
                    st.write("**🔍 Detailed Analysis:**")
                    st.write(gemini_analysis['detailed_analysis'])
                
                if gemini_analysis.get('issues'):
                    st.write("**⚠️ Issues Identified:**")
                    for issue in gemini_analysis['issues']:
                        st.warning(f"• {issue}")
                
                if gemini_analysis.get('summary'):
                    st.write("**📝 Summary:**")
                    st.write(gemini_analysis['summary'])
                    
                # Show severity
                severity = gemini_analysis.get('severity', 'medium')
                severity_color = {'low': '🟢', 'medium': '🟡', 'high': '🔴'}.get(severity, '🟡')
                st.write(f"**Risk Level:** {severity_color} {severity.upper()}")
            else:
                st.info("No Gemini AI analysis available for this claim")
        
        with tab3:
            st.write("**📄 Document Sources:**")
            sources = claim.get('document_sources', '')
            if sources:
                for source in sources.split(', '):
                    st.write(f"• {source}")
            else:
                st.write("No document sources recorded")
        
        with tab4:
            st.write("**🔍 Complete Claim Data:**")
            full_data = claim.get('full_claim_data', {})
            if full_data:
                st.json(full_data)
            else:
                st.write("No detailed data available")
                
    except Exception as e:
        st.error(f"Error loading claim details: {str(e)}")


def claims_to_service_page():
    """Display approved valid claims ready to be serviced"""
    st.header("🎯 Claims to be Serviced")
    st.markdown("**Queue of approved valid claims ready for processing**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        # Get claims approved for service
        service_claims = processor.get_claims_to_service()
        
        if not service_claims:
            st.info("📭 No claims approved for service yet")
            st.markdown("*Valid claims will appear here after being approved in the Valid Claims section*")
            return
        
        st.success(f"✅ Found {len(service_claims)} claims ready for service")
        
        # Display service queue
        for claim in service_claims:
            with st.expander(f"🎯 Service Queue: {claim.get('claim_id', 'Unknown ID')}", expanded=True):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**📋 Claim ID:** {claim.get('claim_id', 'N/A')}")
                    st.write(f"**🏢 Insured:** {claim.get('insured_name', 'N/A')}")
                    st.write(f"**📅 Approved:** {claim.get('approved_date', 'N/A')}")
                    st.write(f"**👤 Approved by:** {claim.get('approved_by', 'N/A')}")
                
                with col2:
                    st.info("**Status: Ready for Service** ✅")
                    if st.button("🚀 Process Claim", key=f"process_{claim.get('claim_id')}"):
                        st.success("Claim sent to processing department")
        
    except Exception as e:
        st.error(f"❌ Error loading claims to service: {str(e)}")
        st.code(str(e))


def outgoing_emails_page():
    """Display rejection email drafts for approved invalid claims"""
    st.header("📧 Outgoing Emails")
    st.markdown("**Rejection email drafts for approved invalid claims**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        # Get outgoing emails
        outgoing_emails = processor.get_outgoing_emails()
        
        if not outgoing_emails:
            st.info("No outgoing emails generated yet")
            st.markdown("*Email drafts will appear here after invalid claims are approved for rejection*")
            return
        
        st.info(f"Found {len(outgoing_emails)} email drafts ready to send")
        
        # Display each email draft
        for i, email in enumerate(outgoing_emails):
            with st.expander(f"📧 {email['claim_id']} - {email['insured_name'] or 'Unknown'}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**To:** {email['insured_name'] or 'Unknown'}")
                    st.write(f"**Claim ID:** {email['claim_id']}")
                    if email['claim_amount']:
                        st.write(f"**Claim Amount:** {email['currency']} {email['claim_amount']:,.2f}")
                    st.write(f"**Approved by:** {email['approved_by']}")
                    st.write(f"**Created:** {email['approved_date'][:19] if email['approved_date'] else 'N/A'}")
                    
                    # Email status
                    email_status = email.get('email_status', 'draft')
                    status_colors = {
                        'draft': '🟡',
                        'ready_to_send': '🔵',
                        'sent': '🟢',
                        'hold': '🟠'
                    }
                    st.write(f"**Email Status:** {status_colors.get(email_status, '⚪')} {email_status.upper()}")
                
                with col2:
                    st.write("**Actions:**")
                    
                    # Email actions
                    if email_status == 'draft':
                        if st.button(f"✅ Mark Ready to Send", key=f"ready_{email['claim_id']}", 
                                    type="primary", use_container_width=True):
                            st.success("Email marked as ready to send!")
                    
                    if st.button(f"📋 Copy Email", key=f"copy_{email['claim_id']}", 
                                use_container_width=True):
                        st.success("Email copied to clipboard!")
                
                # Display the email draft
                st.write("**📧 Email Draft:**")
                email_draft = email.get('email_draft', 'No email draft available')
                st.text_area(
                    "Email Content:",
                    value=email_draft,
                    height=400,
                    key=f"email_content_{email['claim_id']}",
                    help="You can edit this email before sending"
                )
                
                # Download email as text file
                st.download_button(
                    label="💾 Download Email Draft",
                    data=email_draft,
                    file_name=f"rejection_email_{email['claim_id']}.txt",
                    mime="text/plain",
                    key=f"download_{email['claim_id']}"
                )
                
                # Show rejection reasons
                if email.get('rejection_reasons'):
                    st.write("**🚫 Rejection Reasons:**")
                    st.error(email['rejection_reasons'])
        
    except Exception as e:
        st.error(f"Error loading outgoing emails: {str(e)}")
        import traceback
        st.code(traceback.format_exc())


if __name__ == "__main__":
    main()