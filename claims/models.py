import uuid

from django.db import models

# Create your models here.
class Claim(models.Model):
    """Claims populated entirely from LLM document analysis"""
    CLAIM_STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('document_processing', 'Processing Documents'),
        ('llm_analysis', 'LLM Analysis in Progress'),
        ('under_review', 'Under Review'),
        ('verified', 'Verified'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('paid', 'Paid'),
        ('escalated', 'Escalated')
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_documents = models.ManyToManyField(Document, related_name='claims')
    related_contract = models.ForeignKey('core.InsuranceContract', on_delete=models.SET_NULL, null=True, blank=True)

    # All core data extracted by LLM from documents
    claim_data = models.JSONField()  # Complete claim information from LLM

    # LLM-extracted key fields for queries
    claim_number = models.CharField(max_length=200, null=True, blank=True)
    claimant_info = models.JSONField()  # All claimant details from LLM
    incident_details = models.JSONField()  # Full incident information
    financial_details = models.JSONField()  # All amounts and financial data
    supporting_evidence = models.JSONField()  # Evidence analysis from LLM

    # LLM Analysis Results
    claim_validity_analysis = models.JSONField()  # LLM assessment of claim validity
    policy_coverage_analysis = models.JSONField()  # LLM analysis against policy
    risk_indicators = models.JSONField()  # LLM-identified risk factors
    fraud_analysis = models.JSONField()  # LLM fraud assessment
    precedent_analysis = models.JSONField()  # LLM analysis of similar claims

    # Processing metadata
    status = models.CharField(max_length=30, choices=CLAIM_STATUS_CHOICES, default='submitted')
    llm_confidence_score = models.FloatField(null=True, blank=True)
    processing_logs = models.JSONField(default=list)  # Track LLM processing steps
    human_override = models.JSONField(null=True, blank=True)  # Manual adjustments

    assigned_agent = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ClaimVerification(models.Model):
    """LLM-powered claim verification results"""
    claim = models.OneToOneField(Claim, on_delete=models.CASCADE)

    # LLM Verification Results
    document_authenticity = models.JSONField()  # LLM document verification
    policy_alignment = models.JSONField()  # LLM policy compliance check
    amount_justification = models.JSONField()  # LLM amount validation
    timeline_verification = models.JSONField()  # LLM timeline analysis
    evidence_sufficiency = models.JSONField()  # LLM evidence assessment

    # AI Recommendations
    recommendation = models.CharField(max_length=50)  # approve/reject/investigate/escalate
    confidence_level = models.FloatField()
    reasoning = models.TextField()  # LLM explanation
    required_actions = models.JSONField()  # LLM-suggested next steps

    verification_timestamp = models.DateTimeField(auto_now_add=True)
    llm_model_version = models.CharField(max_length=100)  # Track which model was used


class DynamicEntity(models.Model):
    """Store any entity type discovered by LLM"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity_type = models.CharField(max_length=100)  # person, organization, location, etc.
    entity_name = models.CharField(max_length=255)
    entity_data = models.JSONField()  # All attributes discovered by LLM
    confidence_score = models.FloatField()

    # Relationships
    source_document = models.ForeignKey(Document, on_delete=models.CASCADE)
    related_claims = models.ManyToManyField(Claim, blank=True)
    related_contracts = models.ManyToManyField('core.InsuranceContract', blank=True)

    created_at = models.DateTimeField(auto_now_add=True)