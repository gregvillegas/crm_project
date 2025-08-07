from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponse
import csv
import io
from openpyxl import load_workbook
from .models import Territory, Customer, SalesPerson, CustomerTransferHistory
from .forms import CustomerForm, FileUploadForm, CustomerTransferForm, CustomerSearchForm
from .utils import get_accessible_customers, can_view_customer, can_edit_customer, get_user_role


@login_required
def customer_list(request):
    form = CustomerSearchForm(request.GET)
    customers = get_accessible_customers(request.user)
    
    if form.is_valid():
        search = form.cleaned_data.get('search')
        industry = form.cleaned_data.get('industry')
        territory = form.cleaned_data.get('territory')
        sales_person = form.cleaned_data.get('sales_person')
        
        if search:
            customers = customers.filter(
                Q(customer_name__icontains=search) |
                Q(contact_person__icontains=search) |
                Q(contact_email__icontains=search)
            )
        
        if industry:
            customers = customers.filter(industry=industry)
        
        if territory:
            customers = customers.filter(territory=territory)
        
        if sales_person:
            customers = customers.filter(sales_person=sales_person)
    
    context = {
        'customers': customers,
        'form': form,
        'total_customers': customers.count()
    }
    return render(request, 'crm_app/customer_list.html', context)


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    
    # Check if user has permission to view this customer
    if not can_view_customer(request.user, customer):
        messages.error(request, 'You do not have permission to view this customer.')
        return redirect('customer_list')
    
    transfer_history = customer.transfer_history.all()[:10]  # Latest 10 transfers
    
    context = {
        'customer': customer,
        'transfer_history': transfer_history
    }
    return render(request, 'crm_app/customer_detail.html', context)


@login_required
def customer_create(request):
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save()
            messages.success(request, f'Customer "{customer.customer_name}" created successfully!')
            return redirect('customer_detail', pk=customer.pk)
    else:
        form = CustomerForm()
    
    return render(request, 'crm_app/customer_form.html', {'form': form, 'title': 'Add New Customer'})


@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    
    # Check if user has permission to edit this customer
    if not can_edit_customer(request.user, customer):
        messages.error(request, 'You do not have permission to edit this customer.')
        return redirect('customer_detail', pk=customer.pk)
    
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            # Check if sales person is being changed
            old_sales_person = customer.sales_person
            new_customer = form.save()
            
            if old_sales_person != new_customer.sales_person:
                # Create transfer history
                CustomerTransferHistory.objects.create(
                    customer=new_customer,
                    from_sales_person=old_sales_person,
                    to_sales_person=new_customer.sales_person,
                    transferred_by=request.user,
                    reason="Updated via customer edit form"
                )
                messages.success(request, f'Customer transferred to {new_customer.sales_person}')
            
            messages.success(request, f'Customer "{customer.customer_name}" updated successfully!')
            return redirect('customer_detail', pk=customer.pk)
    else:
        form = CustomerForm(instance=customer)
    
    return render(request, 'crm_app/customer_form.html', {
        'form': form, 
        'customer': customer,
        'title': f'Edit {customer.customer_name}'
    })


@login_required
def customer_transfer(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    
    # Check if user has permission to transfer this customer
    if not can_edit_customer(request.user, customer):
        messages.error(request, 'You do not have permission to transfer this customer.')
        return redirect('customer_detail', pk=customer.pk)
    
    if request.method == 'POST':
        form = CustomerTransferForm(request.POST, customer=customer)
        if form.is_valid():
            transfer = form.save(commit=False)
            transfer.customer = customer
            transfer.from_sales_person = customer.sales_person
            transfer.transferred_by = request.user
            transfer.save()
            
            # Update customer's sales person
            customer.sales_person = transfer.to_sales_person
            customer.save()
            
            messages.success(request, f'Customer "{customer.customer_name}" transferred to {transfer.to_sales_person}')
            return redirect('customer_detail', pk=customer.pk)
    else:
        form = CustomerTransferForm(customer=customer)
    
    return render(request, 'crm_app/customer_transfer.html', {
        'form': form,
        'customer': customer
    })


@login_required
def import_customers(request):
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                file = request.FILES['file']
                
                # Expected columns
                expected_columns = [
                    'customer_name', 'contact_person', 'contact_phone', 
                    'contact_email', 'company_address', 'sales_person_id'
                ]
                # Optional columns
                optional_columns = ['territory_name']
                
                data_rows = []
                
                # Read file based on extension
                if file.name.endswith('.csv'):
                    # Read CSV file
                    decoded_file = file.read().decode('utf-8')
                    csv_reader = csv.DictReader(io.StringIO(decoded_file))
                    headers = csv_reader.fieldnames
                    data_rows = list(csv_reader)
                    
                elif file.name.endswith(('.xlsx', '.xls')):
                    # Read Excel file
                    workbook = load_workbook(file)
                    sheet = workbook.active
                    headers = [cell.value for cell in sheet[1]]
                    
                    for row in sheet.iter_rows(min_row=2, values_only=True):
                        if any(row):  # Skip empty rows
                            row_dict = dict(zip(headers, row))
                            data_rows.append(row_dict)
                else:
                    messages.error(request, 'Unsupported file format. Please use CSV or Excel files.')
                    return render(request, 'crm_app/import_customers.html', {'form': form})
                
                # Check if all required columns are present
                missing_columns = [col for col in expected_columns if col not in headers]
                if missing_columns:
                    messages.error(request, f'Missing columns: {", ".join(missing_columns)}')
                    return render(request, 'crm_app/import_customers.html', {'form': form})
                
                imported_count = 0
                error_count = 0
                
                for index, row in enumerate(data_rows, 1):
                    try:
                        # Get territory by name
                        territory = None
                        if row.get('territory_name'):
                            try:
                                territory = Territory.objects.get(name=row['territory_name'])
                            except Territory.DoesNotExist:
                                pass
                        
                        # Get sales person by employee_id
                        sales_person = None
                        if row.get('sales_person_id'):
                            try:
                                sales_person = SalesPerson.objects.get(employee_id=row['sales_person_id'])
                            except SalesPerson.DoesNotExist:
                                pass
                        
                        # Check if customer with same email already exists
                        if Customer.objects.filter(contact_email=row['contact_email']).exists():
                            error_count += 1
                            continue
                        
                        # Create customer
                        Customer.objects.create(
                            customer_name=row['customer_name'],
                            contact_person=row['contact_person'],
                            contact_phone=str(row['contact_phone']),
                            contact_email=row['contact_email'],
                            company_address=row['company_address'],
                            territory=territory,
                            sales_person=sales_person
                        )
                        imported_count += 1
                        
                    except Exception as e:
                        error_count += 1
                        print(f"Error importing row {index}: {str(e)}")
                
                if imported_count > 0:
                    messages.success(request, f'Successfully imported {imported_count} customers!')
                if error_count > 0:
                    messages.warning(request, f'{error_count} rows had errors and were skipped.')
                
                return redirect('customer_list')
                
            except Exception as e:
                messages.error(request, f'Error processing file: {str(e)}')
    else:
        form = FileUploadForm()
    
    return render(request, 'crm_app/import_customers.html', {'form': form})


@login_required
def transfer_history(request):
    transfers = CustomerTransferHistory.objects.all()[:100]  # Latest 100 transfers
    
    # Filter by customer if provided
    customer_id = request.GET.get('customer')
    if customer_id:
        transfers = transfers.filter(customer_id=customer_id)
    
    context = {
        'transfers': transfers
    }
    return render(request, 'crm_app/transfer_history.html', context)


def dashboard(request):
    # Basic dashboard with statistics based on user role
    if request.user.is_authenticated:
        accessible_customers = get_accessible_customers(request.user)
        total_customers = accessible_customers.count()
        
        # Get accessible sales persons for this user
        from .utils import get_accessible_sales_persons
        accessible_sales_persons = get_accessible_sales_persons(request.user)
        total_sales_persons = accessible_sales_persons.count()
        
        # Show recent transfers and customers based on access level
        recent_transfers = CustomerTransferHistory.objects.filter(
            customer__in=accessible_customers
        )[:5]
        recent_customers = accessible_customers[:5]
    else:
        total_customers = 0
        total_sales_persons = 0
        recent_transfers = []
        recent_customers = []
    
    context = {
        'total_customers': total_customers,
        'total_sales_persons': total_sales_persons,
        'recent_transfers': recent_transfers,
        'recent_customers': recent_customers
    }
    return render(request, 'crm_app/dashboard.html', context)


@login_required
def my_customers(request):
    """View for users to see their accessible customers based on role"""
    user_role = get_user_role(request.user)
    customers = get_accessible_customers(request.user)
    
    # Add role-specific context
    context = {
        'customers': customers,
        'user_role': user_role,
        'total_customers': customers.count()
    }
    
    if user_role == 'sales_person':
        context['title'] = 'My Customers'
        context['description'] = 'Customers assigned to you'
    elif user_role == 'supervisor':
        context['title'] = 'Group Customers'
        context['description'] = 'Customers from your supervised groups'
    elif user_role == 'team_head':
        context['title'] = 'Team Customers'
        context['description'] = 'Customers from your team groups'
    elif user_role == 'admin':
        context['title'] = 'All Customers'
        context['description'] = 'All customers in the system'
    else:
        context['title'] = 'No Access'
        context['description'] = 'You do not have access to customer data'
    
    return render(request, 'crm_app/my_customers.html', context)
