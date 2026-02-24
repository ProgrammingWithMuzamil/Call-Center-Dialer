from django.contrib import admin
from .models import Category, ContactEntry


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    ordering = ['name']


@admin.register(ContactEntry)
class ContactEntryAdmin(admin.ModelAdmin):
    list_display = ['category', 'upload_type', 'upload_date', 'created_at', 'get_numbers_count']
    list_filter = ['upload_type', 'category', 'upload_date']
    search_fields = ['category__name', 'content']
    date_hierarchy = 'upload_date'
    ordering = ['-created_at']
    
    def get_numbers_count(self, obj):
        return len([line for line in obj.content.split('\n') if line.strip()])
    get_numbers_count.short_description = 'Numbers Count'
