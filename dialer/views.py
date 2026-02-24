from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.http import HttpResponse, Http404
from django.db.models import Q
from .models import Category, ContactEntry
from .forms import CategoryForm, UploadForm, SearchForm, UserCreateForm, UserEditForm
import csv
import io

User = get_user_model()


@login_required
def dashboard(request):
    """Main dashboard view"""
    categories = Category.objects.all()
    all_entries = ContactEntry.objects.all().order_by('-created_at')
    
    context = {
        'categories': categories,
        'all_entries': all_entries,
        'total_categories': categories.count(),
        'total_entries': ContactEntry.objects.count(),
    }
    return render(request, 'dialer/dashboard.html', context)


@login_required
def upload_contacts(request):
    """Upload contacts via CSV or manual entry"""
    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = form.cleaned_data.get('csv_file')
            manual_numbers = form.cleaned_data.get('manual_numbers')
            category = form.cleaned_data['category']
            upload_date = form.cleaned_data['upload_date']
            
            if csv_file:
                # Handle CSV upload
                try:
                    content = csv_file.read().decode('utf-8')
                    # Validate CSV content
                    csv_reader = csv.reader(io.StringIO(content))
                    numbers = []
                    for row in csv_reader:
                        if row:  # Skip empty rows
                            numbers.extend(row)
                    
                    # Keep original filename for uploaded files
                    filename = csv_file.name
                    
                    contact_entry = ContactEntry.objects.create(
                        category=category,
                        upload_type='csv',
                        upload_date=upload_date,
                        content='\n'.join(numbers),
                        original_filename=filename
                    )
                    messages.success(request, f'CSV file uploaded successfully! {len(numbers)} numbers processed.')
                    
                except Exception as e:
                    messages.error(request, f'Error processing CSV file: {str(e)}')
                    
            else:
                # Handle manual entry - save as CSV
                numbers_list = [line.strip() for line in manual_numbers.split('\n') if line.strip()]
                filename = f"{category.name}_{upload_date}.csv"
                
                contact_entry = ContactEntry.objects.create(
                    category=category,
                    upload_type='manual',
                    upload_date=upload_date,
                    content='\n'.join(numbers_list),
                    original_filename=filename
                )
                messages.success(request, f'Numbers added successfully! {len(numbers_list)} numbers processed.')
            
            return redirect('dashboard')
    else:
        form = UploadForm()
    
    return render(request, 'dialer/upload.html', {'form': form})


@login_required
def add_category(request):
    """Add new category"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('add_category')
    else:
        form = CategoryForm()
    
    categories = Category.objects.all().order_by('name')
    return render(request, 'dialer/add_category.html', {
        'form': form,
        'categories': categories
    })


@login_required
def search_contacts(request):
    """Search for specific phone numbers across all files"""
    form = SearchForm(request.GET or None)
    search_results = []
    
    if form.is_valid() and form.cleaned_data.get('search_number'):
        search_number = form.cleaned_data['search_number'].strip()
        if search_number:
            # Search through all contact entries
            all_contacts = ContactEntry.objects.all()
            
            for contact in all_contacts:
                # Split content into individual numbers
                numbers = [num.strip() for num in contact.content.split('\n') if num.strip()]
                
                # Check if search number exists in this contact entry
                if search_number in numbers:
                    # Generate filename for this contact
                    if contact.original_filename:
                        filename = contact.original_filename
                    else:
                        filename = f"{contact.category.name}_{contact.upload_date}.csv"
                    
                    search_results.append({
                        'number': search_number,
                        'filename': filename,
                        'contact_id': contact.id,
                        'category': contact.category.name,
                        'upload_date': contact.upload_date
                    })
    
    return render(request, 'dialer/search.html', {
        'form': form,
        'search_results': search_results,
        'search_number': form.cleaned_data.get('search_number', '') if form.is_valid() else ''
    })


@login_required
def view_by_category(request):
    """View contacts with date and category filtering"""
    categories = Category.objects.all()
    
    # Get filter parameters
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    selected_categories = request.GET.getlist('categories')
    
    # Get all entries
    entries = ContactEntry.objects.all()
    
    # Apply date filters if provided
    if date_from:
        entries = entries.filter(upload_date__gte=date_from)
    if date_to:
        entries = entries.filter(upload_date__lte=date_to)
    
    # Apply category filter if provided
    if selected_categories:
        if 'all' not in selected_categories:
            entries = entries.filter(category__id__in=selected_categories)
        # If 'all' is selected, don't filter by category (include all categories)
    
    # Order by upload date 
    entries = entries.order_by('-upload_date')
    
    return render(request, 'dialer/view_by_category.html', {
        'categories': categories,
        'entries': entries,
        'date_from': date_from,
        'date_to': date_to,
        'selected_categories': selected_categories,
        'total_entries': entries.count()
    })


@login_required
def export_filtered_results(request):
    """Export filtered results as a single CSV"""
    # Get filter parameters
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    selected_categories = request.GET.getlist('categories')
    
    # Get all entries
    entries = ContactEntry.objects.all()
    
    # Apply date filters if provided
    if date_from:
        entries = entries.filter(upload_date__gte=date_from)
    if date_to:
        entries = entries.filter(upload_date__lte=date_to)
    
    # Apply category filter if provided
    if selected_categories:
        if 'all' not in selected_categories:
            entries = entries.filter(category__id__in=selected_categories)
        # If 'all' is selected, don't filter by category (include all categories)
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    
    # Generate filename based on filters
    filename_parts = ['export']
    if date_from:
        filename_parts.append(f"from_{date_from}")
    if date_to:
        filename_parts.append(f"to_{date_to}")
    if selected_categories and 'all' not in selected_categories:
        category_names = [Category.objects.get(id=cid).name for cid in selected_categories]
        filename_parts.append(f"categories_{'_'.join(category_names)}")
    
    filename = f"{'_'.join(filename_parts)}.csv"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Create CSV writer
    writer = csv.writer(response)
    writer.writerow(['Upload Date', 'Phone Number'])  # Header
    
    # Process all filtered entries
    total_numbers = 0
    for entry in entries:
        # Split content into individual numbers
        numbers = [num.strip() for num in entry.content.split('\n') if num.strip()]
        total_numbers += len(numbers)
        
        # Write each number with its upload date
        for number in numbers:
            writer.writerow([entry.upload_date, number])
    
    # Add debug info to response headers
    response['X-Debug-Entries'] = str(entries.count())
    response['X-Debug-Numbers'] = str(total_numbers)
    response['X-Debug-DateFrom'] = str(date_from)
    response['X-Debug-DateTo'] = str(date_to)
    response['X-Debug-Categories'] = str(selected_categories)
    
    return response


@login_required
def export_category(request, category_id):
    """Export all files from a category as a single CSV"""
    category = get_object_or_404(Category, id=category_id)
    entries = ContactEntry.objects.filter(category=category)
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{category.name}_export.csv"'
    
    # Create CSV writer
    writer = csv.writer(response)
    writer.writerow(['Upload Date', 'Phone Number'])  # Header
    
    # Process all entries in this category
    for entry in entries:
        # Split content into individual numbers
        numbers = [num.strip() for num in entry.content.split('\n') if num.strip()]
        
        # Write each number with its upload date
        for number in numbers:
            writer.writerow([entry.upload_date, number])
    
    return response


@login_required
def download_contact(request, contact_id):
    """Download contact entry as CSV file"""
    contact = get_object_or_404(ContactEntry, id=contact_id)
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    
    # Generate filename
    if contact.original_filename:
        filename = contact.original_filename
    else:
        filename = f"{contact.category.name}_{contact.upload_date}.csv"
    
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    # Create CSV writer
    writer = csv.writer(response)
    writer.writerow(['Phone Number'])  # Header
    
    # Write each number as a separate row
    numbers = [num.strip() for num in contact.content.split('\n') if num.strip()]
    for number in numbers:
        writer.writerow([number])
    
    return response


@login_required
def delete_category(request, category_id):
    """Delete a category"""
    category = get_object_or_404(Category, id=category_id)
    if request.method == 'POST':
        category_name = category.name
        category.delete()
        messages.success(request, f'Category "{category_name}" deleted successfully!')
    return redirect('add_category')


@login_required
def delete_contact(request, contact_id):
    """Delete a contact entry"""
    contact = get_object_or_404(ContactEntry, id=contact_id)
    if request.method == 'POST':
        filename = contact.original_filename or f"{contact.category.name}_{contact.upload_date}.csv"
        contact.delete()
        messages.success(request, f'File "{filename}" deleted successfully!')
    return redirect('dashboard')


# --- User management (all logged-in users) ---

@login_required
def user_list(request):
    """List all users."""
    users = User.objects.all().order_by('email')
    return render(request, 'dialer/user_list.html', {'users': users})


@login_required
def user_add(request):
    """Add a new user (email + password)."""
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {form.cleaned_data["email"]} added successfully.')
            return redirect('user_list')
    else:
        form = UserCreateForm()
    return render(request, 'dialer/user_form.html', {'form': form, 'is_edit': False})


@login_required
def user_edit(request, user_id):
    """Edit a user."""
    user_obj = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user_obj.email} updated successfully.')
            return redirect('user_list')
    else:
        form = UserEditForm(instance=user_obj)
    return render(request, 'dialer/user_form.html', {'form': form, 'user_obj': user_obj, 'is_edit': True})


@login_required
def user_delete(request, user_id):
    """Delete a user. POST only; show confirmation in template."""
    if request.method != 'POST':
        return redirect('user_list')
    user_obj = get_object_or_404(User, pk=user_id)
    email = user_obj.email or user_obj.username
    if user_obj.pk == request.user.pk:
        messages.error(request, 'You cannot delete your own account.')
        return redirect('user_list')
    user_obj.delete()
    messages.success(request, f'User {email} has been deleted.')
    return redirect('user_list')