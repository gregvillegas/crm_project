from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Team(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    team_head = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='headed_teams')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Group(models.Model):
    name = models.CharField(max_length=100)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='groups')
    supervisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='supervised_groups')
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.team.name})"

    class Meta:
        ordering = ['team__name', 'name']
        unique_together = ['team', 'name']


class Territory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    region = models.CharField(max_length=50, blank=True, help_text="Region or area (e.g., North, South, East, West)")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Territories"
        ordering = ['name']


class Industry(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    sector = models.CharField(max_length=50, blank=True, help_text="Business sector (e.g., Technology, Healthcare, Finance)")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Industries"
        ordering = ['name']


class SalesPerson(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    employee_id = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True, related_name='sales_persons')
    territory = models.ForeignKey(Territory, on_delete=models.SET_NULL, null=True, blank=True, related_name='sales_persons')
    
    def __str__(self):
        group_info = f" - {self.group.name}" if self.group else ""
        territory_info = f" - {self.territory.name}" if self.territory else ""
        return f"{self.user.get_full_name()} ({self.employee_id}){group_info}{territory_info}"
    
    def get_accessible_customers(self):
        """Get customers accessible to this sales person (only their own customers)"""
        return Customer.objects.filter(sales_person=self)
    
    class Meta:
        verbose_name = "Sales Person"
        verbose_name_plural = "Sales Persons"


class Customer(models.Model):
    customer_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100)
    contact_phone = models.CharField(max_length=20)
    contact_email = models.EmailField()
    company_address = models.TextField()
    industry = models.ForeignKey(Industry, on_delete=models.SET_NULL, null=True, blank=True, related_name='customers')
    territory = models.ForeignKey(Territory, on_delete=models.SET_NULL, null=True, blank=True, related_name='customers')
    sales_person = models.ForeignKey(SalesPerson, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.customer_name
    
    class Meta:
        ordering = ['-created_at']


class CustomerTransferHistory(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='transfer_history')
    from_sales_person = models.ForeignKey(SalesPerson, on_delete=models.SET_NULL, null=True, blank=True, related_name='transfers_from')
    to_sales_person = models.ForeignKey(SalesPerson, on_delete=models.SET_NULL, null=True, blank=True, related_name='transfers_to')
    transfer_date = models.DateTimeField(default=timezone.now)
    reason = models.TextField(blank=True)
    transferred_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.customer.customer_name} transferred to {self.to_sales_person}"
    
    class Meta:
        ordering = ['-transfer_date']
        verbose_name = "Customer Transfer History"
        verbose_name_plural = "Customer Transfer Histories"
