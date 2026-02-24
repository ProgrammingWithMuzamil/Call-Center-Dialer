from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django import forms
from .models import Category, ContactEntry

User = get_user_model()


class UserCreationFormWithEmail(UserCreationForm):
    """Add user with email and password; username is set from email for login."""
    email = forms.EmailField(required=True, label='Email')

    class Meta:
        model = User
        fields = ('email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove username from the form; we set it from email in save()
        if 'username' in self.fields:
            del self.fields['username']

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'].strip().lower()
        user.username = user.email  # so login with email works
        if commit:
            user.save()
        return user


class UserChangeFormWithEmail(UserChangeForm):
    class Meta:
        model = User
        fields = '__all__'


class CustomUserAdmin(BaseUserAdmin):
    add_form = UserCreationFormWithEmail
    form = UserChangeFormWithEmail
    list_display = ['email', 'username', 'date_joined']
    list_filter = ['date_joined']
    search_fields = ['email', 'username']
    ordering = ['email']
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )


# Unregister default User admin and register with email-based add form
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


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
