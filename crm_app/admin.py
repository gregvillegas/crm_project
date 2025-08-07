from django.contrib import admin
from .models import Team, Group, Territory, Industry, SalesPerson, Customer, CustomerTransferHistory


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'team_head', 'description', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    filter_horizontal = []


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ['name', 'team', 'supervisor', 'description', 'created_at']
    list_filter = ['team', 'created_at']
    search_fields = ['name', 'description']


@admin.register(Territory)
class TerritoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'region', 'description', 'created_at']
    list_filter = ['region', 'created_at']
    search_fields = ['name', 'region', 'description']


@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ['name', 'sector', 'description', 'created_at']
    list_filter = ['sector', 'created_at']
    search_fields = ['name', 'sector', 'description']


@admin.register(SalesPerson)
class SalesPersonAdmin(admin.ModelAdmin):
    list_display = ['user', 'employee_id', 'group', 'territory', 'phone']
    list_filter = ['user__is_active', 'group', 'territory']
    search_fields = ['user__first_name', 'user__last_name', 'employee_id']


class CustomerTransferHistoryInline(admin.TabularInline):
    model = CustomerTransferHistory
    extra = 0
    readonly_fields = ['transfer_date', 'transferred_by']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['customer_name', 'contact_person', 'contact_email', 'industry', 'territory', 'sales_person', 'created_at']
    list_filter = ['industry', 'territory', 'sales_person', 'created_at']
    search_fields = ['customer_name', 'contact_person', 'contact_email']
    inlines = [CustomerTransferHistoryInline]
    
    def save_model(self, request, obj, form, change):
        if change and 'sales_person' in form.changed_data:
            # Create transfer history when sales person changes
            old_obj = Customer.objects.get(pk=obj.pk)
            CustomerTransferHistory.objects.create(
                customer=obj,
                from_sales_person=old_obj.sales_person,
                to_sales_person=obj.sales_person,
                transferred_by=request.user
            )
        super().save_model(request, obj, form, change)


@admin.register(CustomerTransferHistory)
class CustomerTransferHistoryAdmin(admin.ModelAdmin):
    list_display = ['customer', 'from_sales_person', 'to_sales_person', 'transfer_date', 'transferred_by']
    list_filter = ['transfer_date', 'from_sales_person', 'to_sales_person']
    search_fields = ['customer__customer_name']
    readonly_fields = ['transfer_date']
