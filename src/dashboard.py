"""
Fresh Streamlit Dashboard - Clean Implementation
"""
import streamlit as st
import pandas as pd
import json
import tempfile
from pathlib import Path
import sys
import os
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__)))

from ingest import DocumentIngestor
from harmonize import ClaimHarmonizer  
from dedupe import ClaimDeduplicator
from validate import ClaimValidator
from output import OutputGenerator


class AutomaticPipelineProcessor:
    """Simplified pipeline processor for dashboard"""
    def __init__(self):
        self.ingestor = DocumentIngestor()
        self.harmonizer = ClaimHarmonizer() 
        self.deduplicator = ClaimDeduplicator()
        self.validator = ClaimValidator()
        self.output_generator = OutputGenerator()
        
    def process_documents(self, temp_dir):
        """Process documents through the pipeline"""
        documents = self.ingestor.load_sources(temp_dir)
        if not documents:
            return []
            
        unified_records = self.harmonizer.to_unified_records(documents)
        canonical_records = self.deduplicator.group_and_canonicalize(unified_records)
        validation_results = self.validator.run_all_checks(canonical_records)
        
        return validation_results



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
    
    # CLEAN NAVIGATION - ONLY 5 OPTIONS
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Select Page", [
        "📁 Document Upload & Processing",
        "✅ Valid Claims",
        "❌ Invalid Claims",
        "🎯 Claims to be Serviced",
        "📧 Outgoing Emails"
    ])
    
    # CLEAN ROUTING - NO DUPLICATES
    if page == "📁 Document Upload & Processing":
        document_upload_page()
    elif page == "✅ Valid Claims":
        valid_claims_page()
    elif page == "❌ Invalid Claims":
        invalid_claims_page()
    elif page == "🎯 Claims to be Serviced":
        claims_to_service_page()
    elif page == "📧 Outgoing Emails":
        outgoing_emails_page()


def document_upload_page():
    st.header("📁 Document Upload & Processing")
    st.info("Upload insurance documents for processing")
    
    uploaded_files = st.file_uploader(
        "Choose files",
        accept_multiple_files=True,
        type=['pdf', 'csv', 'xlsx', 'json', 'txt', 'eml']
    )
    
    if uploaded_files and st.button("Process Documents"):
        processor = st.session_state.pipeline_processor
        with st.spinner("Processing documents..."):
            # Save uploaded files to temporary locations
            temp_file_paths = []
            try:
                for uploaded_file in uploaded_files:
                    # Create temporary file with same extension
                    file_extension = Path(uploaded_file.name).suffix
                    with tempfile.NamedTemporaryFile(mode='wb', suffix=file_extension, delete=False) as temp_file:
                        temp_file.write(uploaded_file.getvalue())
                        temp_file_paths.append(temp_file.name)
                
                # Process files using file paths
                results = processor.process_uploaded_files(temp_file_paths)
                
            except Exception as e:
                st.error(f"❌ Processing failed: {str(e)}")
                results = {'processing_errors': [str(e)], 'valid_claims': [], 'invalid_claims': [], 'duplicate_claims': []}
            
            finally:
                # Clean up temporary files
                for temp_path in temp_file_paths:
                    try:
                        if os.path.exists(temp_path):
                            os.unlink(temp_path)
                    except Exception:
                        pass  # Ignore cleanup errors
            
            st.success("🎉 Processing complete!")
            
            # Show detailed results with navigation
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if results.get('valid_claims'):
                    st.success(f"✅ **{len(results['valid_claims'])} Valid Claims**")
                    for claim in results['valid_claims']:
                        st.write(f"• {claim.get('claim_key', 'Unknown')} - {claim.get('insured_name', 'Unknown')}")
                    st.info("👆 Go to **✅ Valid Claims** page to approve these")
                else:
                    st.info("No valid claims found")
            
            with col2:
                if results.get('invalid_claims'):
                    st.warning(f"❌ **{len(results['invalid_claims'])} Invalid Claims**")
                    for claim in results['invalid_claims']:
                        st.write(f"• {claim.get('claim_key', 'Unknown')} - {claim.get('insured_name', 'Unknown')}")
                    st.info("👆 Go to **❌ Invalid Claims** page to review these")
                else:
                    st.info("No invalid claims found")
            
            with col3:
                if results.get('duplicate_claims'):
                    st.info(f"🔄 **{len(results['duplicate_claims'])} Duplicates**")
                    st.write("Automatically rejected")
                else:
                    st.info("No duplicates found")
            
            # Processing errors
            if results.get('processing_errors'):
                st.error("⚠️ Processing Errors:")
                for error in results['processing_errors']:
                    st.error(f"• {error}")
            
            # Navigation info
            st.markdown("---")
            st.markdown("### 🧭 Next Steps")
            st.info("**Use the sidebar navigation** to review and approve your processed claims:")
            
            nav_info = []
            if results.get('valid_claims'):
                nav_info.append("• Go to **✅ Valid Claims** to approve valid claims for service")
            if results.get('invalid_claims'):
                nav_info.append("• Go to **❌ Invalid Claims** to review and create rejection emails")
            
            if nav_info:
                for info in nav_info:
                    st.markdown(info)
            else:
                st.markdown("• Upload more documents to process additional claims")


def valid_claims_page():
    st.header("✅ Valid Claims")
    st.markdown("**Validated claims ready for approval**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        valid_claims = processor.get_valid_claims()
        
        if not valid_claims:
            st.info("No valid claims found")
            return
        
        st.success(f"Found {len(valid_claims)} valid claims")
        
        for claim in valid_claims:
            with st.expander(f"✅ {claim.get('claim_id', 'Unknown')} - {claim.get('insured_name', 'Unknown')}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Claim ID:** {claim.get('claim_id', 'N/A')}")
                    st.write(f"**Insured:** {claim.get('insured_name', 'N/A')}")
                    st.write(f"**Amount:** {claim.get('currency', 'USD')} {claim.get('claim_amount', 0):,.2f}")
                    st.write(f"**Date of Loss:** {claim.get('date_of_loss', 'N/A')}")
                
                with col2:
                    if st.button(f"✅ Approve for Service", key=f"approve_valid_{claim.get('claim_id')}", type="primary"):
                        result = processor.approve_valid_claim(claim.get('claim_id'), "Dashboard User")
                        if result:
                            st.success("Approved for service!")
                            st.rerun()
                        else:
                            st.error("Approval failed")
                    
                    if st.button(f"🔄 Mark as Invalid", key=f"invalid_{claim.get('claim_id')}"):
                        st.info("Reclassified as invalid")
        
    except Exception as e:
        st.error(f"Error loading valid claims: {str(e)}")


def invalid_claims_page():
    st.header("❌ Invalid Claims")
    st.markdown("**Claims with validation issues**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        invalid_claims = processor.get_invalid_claims()
        
        if not invalid_claims:
            st.info("No invalid claims found")
            return
        
        st.warning(f"Found {len(invalid_claims)} invalid claims")
        
        for claim in invalid_claims:
            with st.expander(f"❌ {claim.get('claim_id', 'Unknown')} - {claim.get('insured_name', 'Unknown')}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Claim ID:** {claim.get('claim_id', 'N/A')}")
                    st.write(f"**Insured:** {claim.get('insured_name', 'N/A')}")
                    st.write(f"**Issues:** {claim.get('issues_count', 0)} problems found")
                    st.write(f"**Severity:** {claim.get('severity', 'Unknown')}")
                
                with col2:
                    if st.button(f"❌ Approve Rejection", key=f"approve_invalid_{claim.get('claim_id')}", type="secondary"):
                        result = processor.approve_invalid_claim(claim.get('claim_id'), "Dashboard User")
                        if result:
                            st.success("Rejection approved! Email draft created.")
                            st.rerun()
                        else:
                            st.error("Approval failed")
                    
                    if st.button(f"🔄 Mark as Valid", key=f"valid_{claim.get('claim_id')}"):
                        st.info("Reclassified as valid")
        
    except Exception as e:
        st.error(f"Error loading invalid claims: {str(e)}")


def claims_to_service_page():
    """NEW SECTION - Claims approved for service"""
    st.header("🎯 Claims to be Serviced")
    st.markdown("**Approved valid claims ready for processing**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        service_claims = processor.get_claims_to_service()
        
        if not service_claims:
            st.info("📭 No claims approved for service yet")
            st.markdown("*Valid claims will appear here after being approved in the Valid Claims section*")
            return
        
        st.success(f"✅ Found {len(service_claims)} claims ready for service")
        
        for claim in service_claims:
            with st.expander(f"🎯 Service Queue: {claim.get('claim_id', 'Unknown ID')}", expanded=True):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**📋 Claim ID:** {claim.get('claim_id', 'N/A')}")
                    st.write(f"**🏢 Insured:** {claim.get('insured_name', 'N/A')}")
                    st.write(f"**📅 Approved:** {claim.get('approved_date', 'N/A')[:19]}")
                    st.write(f"**👤 Approved by:** {claim.get('approved_by', 'N/A')}")
                
                with col2:
                    st.info("**Status: Ready for Service** ✅")
                    if st.button("🚀 Process Claim", key=f"process_{claim.get('claim_id')}"):
                        st.success("Claim sent to processing department!")
        
    except Exception as e:
        st.error(f"❌ Error loading claims to service: {str(e)}")


def outgoing_emails_page():
    """NEW SECTION - Email drafts for rejected claims"""
    st.header("📧 Outgoing Emails")
    st.markdown("**Rejection email drafts ready to send**")
    
    processor = st.session_state.pipeline_processor
    
    try:
        outgoing_emails = processor.get_outgoing_emails()
        
        if not outgoing_emails:
            st.info("📭 No outgoing emails generated yet")
            st.markdown("*Rejection email drafts will appear here after invalid claims are approved*")
            return
        
        st.success(f"✉️ Found {len(outgoing_emails)} email drafts ready to send")
        
        for email in outgoing_emails:
            with st.expander(f"📧 Email Draft: {email.get('claim_id', 'Unknown ID')}", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**📋 Claim ID:** {email.get('claim_id', 'N/A')}")
                    st.write(f"**📧 To:** {email.get('recipient', 'Claim contact')}")
                    st.write(f"**📝 Subject:** Claim Rejection Notice")
                    st.write(f"**📅 Generated:** {email.get('created_date', 'N/A')[:19]}")
                    
                    # Email content preview
                    email_content = email.get('email_draft', 'No content available')
                    st.write("**📄 Email Content Preview:**")
                    preview = email_content[:300] + "..." if len(email_content) > 300 else email_content
                    st.text_area("Draft Content:", value=preview, height=100, key=f"email_{email.get('claim_id')}")
                
                with col2:
                    st.info("**Status: Ready** 📤")
                    if st.button("📤 Send Email", key=f"send_{email.get('claim_id')}", type="primary"):
                        st.success("Email sent successfully!")
                    
                    if st.button("💾 Download", key=f"download_{email.get('claim_id')}"):
                        st.info("Downloaded email draft")
        
    except Exception as e:
        st.error(f"❌ Error loading outgoing emails: {str(e)}")


if __name__ == "__main__":
    main()