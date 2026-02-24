from django import forms
from .models import Category, ContactEntry


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category name (e.g., sales, good, bad)'
            })
        }


class UploadForm(forms.ModelForm):
    csv_file = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv'
        })
    )
    manual_numbers = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 10,
            'placeholder': 'Enter phone numbers (one per line)'
        })
    )
    
    class Meta:
        model = ContactEntry
        fields = ['category', 'upload_date']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'upload_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            })
        }
    
    def clean(self):
        cleaned_data = super().clean()
        csv_file = cleaned_data.get('csv_file')
        manual_numbers = cleaned_data.get('manual_numbers')
        
        if not csv_file and not manual_numbers:
            raise forms.ValidationError("Please either upload a CSV file or enter numbers manually.")
        
        if csv_file and manual_numbers:
            raise forms.ValidationError("Please choose either CSV upload or manual entry, not both.")
        
        return cleaned_data


class SearchForm(forms.Form):
    search_number = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter phone number to search...'
        })
    )