from django.contrib.auth.models import User
from .models import Customer, SalesPerson, Group, Team


def get_user_role(user):
    """
    Determine the role of a user in the organizational hierarchy.
    Returns: 'sales_person', 'supervisor', 'team_head', 'admin', or None
    """
    if user.is_superuser:
        return 'admin'
    
    # Check if user is a team head
    if Team.objects.filter(team_head=user).exists():
        return 'team_head'
    
    # Check if user is a supervisor
    if Group.objects.filter(supervisor=user).exists():
        return 'supervisor'
    
    # Check if user is a sales person
    if SalesPerson.objects.filter(user=user).exists():
        return 'sales_person'
    
    return None


def get_accessible_customers(user):
    """
    Get customers accessible to a user based on their role.
    """
    role = get_user_role(user)
    
    if role == 'admin':
        # Admin can see all customers
        return Customer.objects.all()
    
    elif role == 'team_head':
        # Team head can see all customers from their team's groups
        teams = Team.objects.filter(team_head=user)
        group_ids = []
        for team in teams:
            group_ids.extend(team.groups.values_list('id', flat=True))
        
        sales_person_ids = SalesPerson.objects.filter(
            group_id__in=group_ids
        ).values_list('id', flat=True)
        
        return Customer.objects.filter(sales_person_id__in=sales_person_ids)
    
    elif role == 'supervisor':
        # Supervisor can see customers from their group members
        groups = Group.objects.filter(supervisor=user)
        sales_person_ids = []
        for group in groups:
            sales_person_ids.extend(group.sales_persons.values_list('id', flat=True))
        
        return Customer.objects.filter(sales_person_id__in=sales_person_ids)
    
    elif role == 'sales_person':
        # Sales person can only see their own customers
        try:
            sales_person = SalesPerson.objects.get(user=user)
            return Customer.objects.filter(sales_person=sales_person)
        except SalesPerson.DoesNotExist:
            return Customer.objects.none()
    
    else:
        # No role assigned, no access
        return Customer.objects.none()


def get_accessible_sales_persons(user):
    """
    Get sales persons accessible to a user based on their role.
    """
    role = get_user_role(user)
    
    if role == 'admin':
        # Admin can see all sales persons
        return SalesPerson.objects.all()
    
    elif role == 'team_head':
        # Team head can see all sales persons from their team's groups
        teams = Team.objects.filter(team_head=user)
        group_ids = []
        for team in teams:
            group_ids.extend(team.groups.values_list('id', flat=True))
        
        return SalesPerson.objects.filter(group_id__in=group_ids)
    
    elif role == 'supervisor':
        # Supervisor can see sales persons from their groups
        groups = Group.objects.filter(supervisor=user)
        sales_person_ids = []
        for group in groups:
            sales_person_ids.extend(group.sales_persons.values_list('id', flat=True))
        
        return SalesPerson.objects.filter(id__in=sales_person_ids)
    
    elif role == 'sales_person':
        # Sales person can only see themselves
        try:
            return SalesPerson.objects.filter(user=user)
        except SalesPerson.DoesNotExist:
            return SalesPerson.objects.none()
    
    else:
        # No role assigned, no access
        return SalesPerson.objects.none()


def can_view_customer(user, customer):
    """
    Check if a user can view a specific customer.
    """
    accessible_customers = get_accessible_customers(user)
    return accessible_customers.filter(id=customer.id).exists()


def can_edit_customer(user, customer):
    """
    Check if a user can edit a specific customer.
    For now, same as view permission, but can be extended.
    """
    return can_view_customer(user, customer)
