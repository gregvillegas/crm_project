from django import forms
from django.contrib.auth.models import User
from .models import Territory, Industry, Customer, SalesPerson, CustomerTransferHistory


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['customer_name', 'contact_person', 'contact_phone', 'contact_email', 'company_address', 'industry', 'territory', 'sales_person']
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'company_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'industry': forms.Select(attrs={'class': 'form-select'}),
            'territory': forms.Select(attrs={'class': 'form-select'}),
            'sales_person': forms.Select(attrs={'class': 'form-select'}),
        }


class FileUploadForm(forms.Form):
    file = forms.FileField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.csv,.xlsx,.xls'
        }),
        help_text='Upload CSV or Excel file with customer data'
    )


class CustomerTransferForm(forms.ModelForm):
    class Meta:
        model = CustomerTransferHistory
        fields = ['to_sales_person', 'reason']
        widgets = {
            'to_sales_person': forms.Select(attrs={'class': 'form-select'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        customer = kwargs.pop('customer', None)
        super().__init__(*args, **kwargs)
        
        if customer and customer.sales_person:
            # Exclude current sales person from the choices
            self.fields['to_sales_person'].queryset = SalesPerson.objects.exclude(
                id=customer.sales_person.id
            )


class CustomerSearchForm(forms.Form):
    search = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by customer name, contact person, or email...'
        })
    )
    industry = forms.ModelChoiceField(
        queryset=Industry.objects.all(),
        required=False,
        empty_label="All Industries",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    territory = forms.ModelChoiceField(
        queryset=Territory.objects.all(),
        required=False,
        empty_label="All Territories",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    sales_person = forms.ModelChoiceField(
        queryset=SalesPerson.objects.all(),
        required=False,
        empty_label="All Sales Persons",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
