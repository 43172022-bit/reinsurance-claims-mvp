# AI-Powered Insurance Claims Processing System

## System Architecture Overview

### Core Components
1. **Document Processing Engine** - Contract & policy analysis
2. **Claims Verification Module** - Policy validation and fraud detection
3. **Financial Analytics Engine** - Reporting and loss ratio optimization
4. **Communication Hub** - Email automation and escalation
5. **Real-time Payment Gateway** - Automated claim payments
6. **Duplicate Detection System** - Claims and policy deduplication

## Project Structure

```
insurance_ai_system/
├── manage.py
├── requirements.txt
├── docker-compose.yml
├── .env.example
├── README.md
│
├── config/
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── apps/
│   ├── __init__.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   ├── permissions.py
│   │   └── utils.py
│   │
│   ├── document_processing/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── ai_processor.py
│   │   ├── contract_analyzer.py
│   │   └── tasks.py
│   │
│   ├── claims/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── validators.py
│   │   ├── fraud_detector.py
│   │   ├── duplicate_checker.py
│   │   └── payment_processor.py
│   │
│   ├── analytics/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── financial_analyzer.py
│   │   └── report_generator.py
│   │
│   ├── notifications/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── email_handler.py
│   │   ├── escalation_manager.py
│   │   └── n8n_integration.py
│   │
│   └── workflows/
│       ├── __init__.py
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       ├── claim_processor.py
│       └── workflow_engine.py
│
├── services/
│   ├── __init__.py
│   ├── openrouter_client.py
│   ├── ai_service.py
│   ├── document_parser.py
│   └── external_apis.py
│
├── utils/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── validators.py
│   ├── helpers.py
│   └── constants.py
│
├── static/
├── media/
├── templates/
├── tests/
└── docs/
    ├── api_documentation.md
    ├── deployment_guide.md
    └── user_manual.md
```

## Core Models

### 1. Core Models (apps/core/models.py)

```python
from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=50, choices=[
        ('agent', 'Claims Agent'),
        ('supervisor', 'Supervisor'),
        ('analyst', 'Financial Analyst'),
        ('admin', 'System Admin')
    ])
    department = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class InsuranceContract(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    contract_number = models.CharField(max_length=100, unique=True)
    contract_type = models.CharField(max_length=50)
    policyholder = models.CharField(max_length=200)
    coverage_amount = models.DecimalField(max_digits=12, decimal_places=2)
    premium = models.DecimalField(max_digits=10, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    terms_conditions = models.JSONField()
    document_file = models.FileField(upload_to='contracts/')
    ai_analysis = models.JSONField(null=True, blank=True)
    status = models.CharField(max_length=20, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
```

### 2. Claims Models (apps/claims/models.py)

```python
class Claim(models.Model):
    CLAIM_STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('verified', 'Verified'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('paid', 'Paid'),
        ('escalated', 'Escalated')
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claim_number = models.CharField(max_length=100, unique=True)
    contract = models.ForeignKey('core.InsuranceContract', on_delete=models.CASCADE)
    claimant = models.CharField(max_length=200)
    incident_date = models.DateField()
    reported_date = models.DateTimeField()
    claim_amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()
    supporting_documents = models.JSONField(default=list)
    status = models.CharField(max_length=20, choices=CLAIM_STATUS_CHOICES, default='submitted')
    ai_verification_score = models.FloatField(null=True, blank=True)
    fraud_risk_score = models.FloatField(null=True, blank=True)
    duplicate_check_result = models.JSONField(null=True, blank=True)
    approved_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    rejection_reason = models.TextField(null=True, blank=True)
    assigned_agent = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class ClaimVerification(models.Model):
    claim = models.OneToOneField(Claim, on_delete=models.CASCADE)
    policy_verification = models.JSONField()
    document_verification = models.JSONField()
    fraud_analysis = models.JSONField()
    ai_recommendation = models.CharField(max_length=50)
    confidence_score = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
```

## AI Service Implementation

### OpenRouter Client (services/openrouter_client.py)

```python
import openai
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class OpenRouterClient:
    def __init__(self):
        self.client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=settings.OPENROUTER_API_KEY,
        )
        
    def analyze_contract(self, contract_text):
        """Analyze insurance contract using free model"""
        try:
            response = self.client.chat.completions.create(
                model="microsoft/phi-3-mini-128k-instruct:free",
                messages=[
                    {"role": "system", "content": """You are an expert insurance contract analyzer. 
                    Analyze the provided insurance contract and extract key information including:
                    - Coverage types and limits
                    - Deductibles and exclusions
                    - Policy terms and conditions
                    - Premium structure
                    - Important dates
                    Return analysis in structured JSON format."""},
                    {"role": "user", "content": f"Analyze this insurance contract:\n\n{contract_text}"}
                ],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Contract analysis failed: {str(e)}")
            return None
            
    def verify_claim(self, claim_data, contract_data):
        """Verify claim against policy terms"""
        try:
            response = self.client.chat.completions.create(
                model="microsoft/phi-3-mini-128k-instruct:free",
                messages=[
                    {"role": "system", "content": """You are an expert insurance claims adjuster.
                    Verify the claim against the policy terms and provide:
                    - Eligibility assessment
                    - Coverage verification
                    - Claim amount validation
                    - Risk factors identification
                    - Recommendation (approve/reject/investigate)
                    Return analysis in structured JSON format with confidence score."""},
                    {"role": "user", "content": f"Claim Data: {claim_data}\n\nPolicy Data: {contract_data}"}
                ],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Claim verification failed: {str(e)}")
            return None
            
    def detect_fraud(self, claim_data, historical_data=None):
        """Analyze claim for fraud indicators"""
        try:
            prompt = f"""Analyze this insurance claim for potential fraud indicators:
            
            Claim Data: {claim_data}
            
            Historical Data: {historical_data or 'None available'}
            
            Look for:
            - Inconsistencies in the claim
            - Suspicious patterns
            - Red flags in timing or amounts
            - Document authenticity issues
            
            Provide fraud risk score (0-100) and detailed analysis in JSON format."""
            
            response = self.client.chat.completions.create(
                model="microsoft/phi-3-mini-128k-instruct:free",
                messages=[
                    {"role": "system", "content": "You are a fraud detection specialist."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Fraud detection failed: {str(e)}")
            return None
```

### Claims Processing Service (apps/claims/validators.py)

```python
import json
from services.openrouter_client import OpenRouterClient
from .models import Claim, ClaimVerification
from apps.core.models import InsuranceContract

class ClaimValidator:
    def __init__(self):
        self.ai_client = OpenRouterClient()
        
    def validate_claim(self, claim_id):
        """Main validation workflow"""
        claim = Claim.objects.get(id=claim_id)
        contract = claim.contract
        
        # Step 1: Policy Verification
        policy_check = self._verify_policy_coverage(claim, contract)
        
        # Step 2: Document Verification
        doc_check = self._verify_supporting_documents(claim)
        
        # Step 3: Fraud Detection
        fraud_analysis = self._detect_fraud(claim)
        
        # Step 4: Generate AI Recommendation
        recommendation = self._generate_recommendation(
            policy_check, doc_check, fraud_analysis
        )
        
        # Save verification results
        verification = ClaimVerification.objects.create(
            claim=claim,
            policy_verification=policy_check,
            document_verification=doc_check,
            fraud_analysis=fraud_analysis,
            ai_recommendation=recommendation['decision'],
            confidence_score=recommendation['confidence']
        )
        
        # Update claim status
        self._update_claim_status(claim, recommendation)
        
        return verification
        
    def _verify_policy_coverage(self, claim, contract):
        """Verify claim against policy terms"""
        claim_data = {
            'claim_amount': str(claim.claim_amount),
            'incident_date': claim.incident_date.isoformat(),
            'description': claim.description,
            'claimant': claim.claimant
        }
        
        contract_data = {
            'coverage_amount': str(contract.coverage_amount),
            'terms_conditions': contract.terms_conditions,
            'start_date': contract.start_date.isoformat(),
            'end_date': contract.end_date.isoformat(),
            'contract_type': contract.contract_type
        }
        
        result = self.ai_client.verify_claim(claim_data, contract_data)
        return json.loads(result) if result else {}
        
    def _detect_fraud(self, claim):
        """Run fraud detection analysis"""
        claim_data = {
            'amount': str(claim.claim_amount),
            'description': claim.description,
            'incident_date': claim.incident_date.isoformat(),
            'reported_date': claim.reported_date.isoformat(),
            'time_difference': (claim.reported_date.date() - claim.incident_date).days
        }
        
        result = self.ai_client.detect_fraud(claim_data)
        return json.loads(result) if result else {}
```

## API Endpoints

### Claims API (apps/claims/views.py)

```python
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Claim, ClaimVerification
from .serializers import ClaimSerializer, ClaimVerificationSerializer
from .validators import ClaimValidator
from .duplicate_checker import DuplicateChecker
from .payment_processor import PaymentProcessor

class ClaimViewSet(viewsets.ModelViewSet):
    queryset = Claim.objects.all()
    serializer_class = ClaimSerializer
    
    @action(detail=True, methods=['post'])
    def validate_claim(self, request, pk=None):
        """Trigger AI validation for a claim"""
        claim = self.get_object()
        validator = ClaimValidator()
        
        try:
            verification = validator.validate_claim(claim.id)
            serializer = ClaimVerificationSerializer(verification)
            return Response(serializer.data)
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def check_duplicates(self, request, pk=None):
        """Check for duplicate claims"""
        claim = self.get_object()
        checker = DuplicateChecker()
        
        duplicates = checker.find_duplicates(claim)
        return Response({'duplicates': duplicates})
    
    @action(detail=True, methods=['post'])
    def process_payment(self, request, pk=None):
        """Process approved claim payment"""
        claim = self.get_object()
        
        if claim.status != 'approved':
            return Response(
                {'error': 'Claim must be approved before payment'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        processor = PaymentProcessor()
        result = processor.process_payment(claim)
        
        return Response(result)
    
    @action(detail=True, methods=['post'])
    def escalate(self, request, pk=None):
        """Escalate claim to supervisor"""
        claim = self.get_object()
        reason = request.data.get('reason', '')
        
        # Implementation for escalation logic
        # Send notification to supervisor
        # Update claim status
        
        return Response({'status': 'escalated'})
```

## N8N Integration

### N8N Webhook Handler (apps/notifications/n8n_integration.py)

```python
import requests
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class N8NIntegration:
    def __init__(self):
        self.webhook_url = settings.N8N_WEBHOOK_URL
        
    def send_claim_notification(self, claim, event_type):
        """Send claim notification via N8N workflow"""
        payload = {
            'event_type': event_type,
            'claim_id': str(claim.id),
            'claim_number': claim.claim_number,
            'claimant': claim.claimant,
            'amount': str(claim.claim_amount),
            'status': claim.status,
            'created_at': claim.created_at.isoformat()
        }
        
        try:
            response = requests.post(
                f"{self.webhook_url}/claim-notification",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            logger.error(f"N8N notification failed: {str(e)}")
            return False
            
    def send_escalation_alert(self, claim, supervisor, reason):
        """Send escalation alert to supervisor"""
        payload = {
            'event_type': 'escalation',
            'claim_id': str(claim.id),
            'claim_number': claim.claim_number,
            'supervisor_email': supervisor.email,
            'reason': reason,
            'urgency': 'high'
        }
        
        try:
            response = requests.post(
                f"{self.webhook_url}/escalation-alert",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            logger.error(f"Escalation alert failed: {str(e)}")
            return False
```

## Financial Analytics

### Report Generator (apps/analytics/report_generator.py)

```python
from django.db.models import Sum, Avg, Count, Q
from django.utils import timezone
from datetime import timedelta
import pandas as pd
from apps.claims.models import Claim
from apps.core.models import InsuranceContract

class FinancialAnalyzer:
    def generate_loss_ratio_report(self, period_days=30):
        """Calculate loss ratios for specified period"""
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=period_days)
        
        # Get claims data
        claims = Claim.objects.filter(
            created_at__date__range=[start_date, end_date]
        )
        
        # Calculate metrics
        total_claims_amount = claims.aggregate(Sum('claim_amount'))['claim_amount__sum'] or 0
        paid_claims_amount = claims.filter(status='paid').aggregate(Sum('approved_amount'))['approved_amount__sum'] or 0
        
        # Get premium data for the period
        contracts = InsuranceContract.objects.filter(
            start_date__lte=end_date,
            end_date__gte=start_date
        )
        total_premiums = contracts.aggregate(Sum('premium'))['premium__sum'] or 0
        
        loss_ratio = (paid_claims_amount / total_premiums) * 100 if total_premiums > 0 else 0
        
        report = {
            'period': f"{start_date} to {end_date}",
            'total_claims': claims.count(),
            'total_claims_amount': float(total_claims_amount),
            'paid_claims_amount': float(paid_claims_amount),
            'total_premiums': float(total_premiums),
            'loss_ratio': round(loss_ratio, 2),
            'claims_by_status': self._get_claims_by_status(claims),
            'fraud_detection_stats': self._get_fraud_stats(claims)
        }
        
        return report
        
    def _get_claims_by_status(self, claims):
        """Get claims count by status"""
        return claims.values('status').annotate(count=Count('id'))
        
    def _get_fraud_stats(self, claims):
        """Get fraud detection statistics"""
        high_risk_claims = claims.filter(fraud_risk_score__gte=70).count()
        medium_risk_claims = claims.filter(
            fraud_risk_score__gte=40,
            fraud_risk_score__lt=70
        ).count()
        
        return {
            'high_risk_claims': high_risk_claims,
            'medium_risk_claims': medium_risk_claims,
            'fraud_prevention_savings': self._calculate_fraud_savings(claims)
        }
```

## Duplicate Detection

### Duplicate Checker (apps/claims/duplicate_checker.py)

```python
from django.db.models import Q
from .models import Claim
from difflib import SequenceMatcher
import re

class DuplicateChecker:
    def find_duplicates(self, claim):
        """Find potential duplicate claims"""
        # Search criteria
        date_range = 30  # days
        amount_tolerance = 0.1  # 10%
        
        potential_duplicates = Claim.objects.filter(
            Q(claimant__iexact=claim.claimant) |
            Q(description__icontains=claim.description[:50]),
            incident_date__range=[
                claim.incident_date - timezone.timedelta(days=date_range),
                claim.incident_date + timezone.timedelta(days=date_range)
            ]
        ).exclude(id=claim.id)
        
        duplicates = []
        
        for potential in potential_duplicates:
            similarity_score = self._calculate_similarity(claim, potential)
            if similarity_score > 0.8:  # 80% similarity threshold
                duplicates.append({
                    'claim_id': str(potential.id),
                    'claim_number': potential.claim_number,
                    'similarity_score': similarity_score,
                    'reasons': self._get_similarity_reasons(claim, potential)
                })
        
        return duplicates
        
    def _calculate_similarity(self, claim1, claim2):
        """Calculate overall similarity between two claims"""
        # Compare different attributes
        name_similarity = SequenceMatcher(None, claim1.claimant, claim2.claimant).ratio()
        desc_similarity = SequenceMatcher(None, claim1.description, claim2.description).ratio()
        
        # Amount similarity
        amount_diff = abs(claim1.claim_amount - claim2.claim_amount)
        max_amount = max(claim1.claim_amount, claim2.claim_amount)
        amount_similarity = 1 - (amount_diff / max_amount) if max_amount > 0 else 1
        
        # Date similarity (closer dates = higher similarity)
        date_diff = abs((claim1.incident_date - claim2.incident_date).days)
        date_similarity = max(0, 1 - (date_diff / 365))  # Normalize by year
        
        # Weighted average
        overall_similarity = (
            name_similarity * 0.3 +
            desc_similarity * 0.4 +
            amount_similarity * 0.2 +
            date_similarity * 0.1
        )
        
        return overall_similarity
```

## Deployment Configuration

### Docker Compose (docker-compose.yml)

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - DATABASE_URL=postgresql://user:password@db:5432/insurance_ai
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - N8N_WEBHOOK_URL=${N8N_WEBHOOK_URL}
    depends_on:
      - db
      - redis
    volumes:
      - ./media:/app/media
      - ./static:/app/static

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=insurance_ai
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6
    ports:
      - "6379:6379"

  celery:
    build: .
    command: celery -A config worker -l info
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/insurance_ai
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
    depends_on:
      - db
      - redis
    volumes:
      - ./media:/app/media

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./static:/app/static
      - ./media:/app/media
    depends_on:
      - web

volumes:
  postgres_data:
```

### Requirements (requirements.txt)

```
Django==4.2.7
djangorestframework==3.14.0
psycopg2-binary==2.9.7
celery==5.3.4
redis==5.0.1
openai==1.3.5
pandas==2.1.3
numpy==1.25.2
Pillow==10.1.0
python-decouple==3.8
django-cors-headers==4.3.1
django-extensions==3.2.3
requests==2.31.0
PyPDF2==3.0.1
python-docx==0.8.11
openpyxl==3.1.2
```

## Key Benefits Implementation

### 1. Loss Ratio Reduction
- AI-powered claim validation ensures only legitimate claims are processed
- Fraud detection prevents fraudulent payouts
- Duplicate detection eliminates multiple payments for same incident

### 2. Real-time Payment Processing
- Automated approval workflow for low-risk claims
- Integration with payment gateways for instant transfers
- Reduced processing time from days to hours

### 3. Enhanced Customer Service
- 24/7 claim submission and status checking
- Automated status updates via email/SMS
- Faster resolution times

### 4. Revenue Optimization
- Better risk assessment leads to improved pricing
- Reduced operational costs through automation
- Data-driven product development insights

### 5. Resource Reallocation
- Staff freed from routine tasks can focus on complex cases
- Enhanced decision-making through AI insights
- Improved supervisor oversight through escalation system

## Next Steps for Implementation

1. **Phase 1**: Set up basic Django structure and core models
2. **Phase 2**: Implement OpenRouter AI integration for document processing
3. **Phase 3**: Build claims validation and fraud detection modules
4. **Phase 4**: Add N8N integration for email automation
5. **Phase 5**: Implement financial analytics and reporting
6. **Phase 6**: Add duplicate detection and payment processing
7. **Phase 7**: Deploy and optimize performance

This comprehensive system leverages free AI models while providing enterprise-grade insurance processing capabilities. The modular architecture allows for incremental development and easy scaling.