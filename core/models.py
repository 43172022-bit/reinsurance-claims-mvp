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