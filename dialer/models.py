from django.db import models
from django.utils import timezone
import os


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Categories"


class ContactEntry(models.Model):
    UPLOAD_TYPE_CHOICES = [
        ('csv', 'CSV File'),
        ('manual', 'Manual Entry'),
    ]
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    upload_type = models.CharField(max_length=10, choices=UPLOAD_TYPE_CHOICES)
    upload_date = models.DateField()
    content = models.TextField(help_text="Phone numbers or file content")
    original_filename = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.category.name} - {self.upload_date} ({self.upload_type})"
    
    def get_file_extension(self):
        return '.csv'
    
    class Meta:
        ordering = ['-created_at']