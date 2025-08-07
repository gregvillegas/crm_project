#!/usr/bin/env python
import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from crm_app.models import Territory, SalesPerson, Customer, CustomerTransferHistory

def create_sample_data():
    print("Creating sample data...")
    
    # Create territories
    territories_data = [
        {'name': 'Northeast', 'region': 'North', 'description': 'New York, Boston, Philadelphia area'},
        {'name': 'Southeast', 'region': 'South', 'description': 'Florida, Georgia, South Carolina area'},
        {'name': 'West Coast', 'region': 'West', 'description': 'California, Oregon, Washington area'},
        {'name': 'Midwest', 'region': 'Central', 'description': 'Illinois, Michigan, Ohio area'},
        {'name': 'Southwest', 'region': 'South', 'description': 'Texas, Arizona, New Mexico area'},
    ]
    
    territories = []
    for territory_data in territories_data:
        territory, created = Territory.objects.get_or_create(
            name=territory_data['name'],
            defaults={
                'region': territory_data['region'],
                'description': territory_data['description']
            }
        )
        territories.append(territory)
        if created:
            print(f"Created territory: {territory}")
    
    # Create some users and sales persons
    users_data = [
        {'username': 'john_sales', 'first_name': 'John', 'last_name': 'Smith', 'email': 'john@company.com', 'employee_id': 'SP001'},
        {'username': 'jane_sales', 'first_name': 'Jane', 'last_name': 'Doe', 'email': 'jane@company.com', 'employee_id': 'SP002'},
        {'username': 'mike_sales', 'first_name': 'Mike', 'last_name': 'Johnson', 'email': 'mike@company.com', 'employee_id': 'SP003'},
    ]
    
    sales_persons = []
    for user_data in users_data:
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults={
                'first_name': user_data['first_name'],
                'last_name': user_data['last_name'],
                'email': user_data['email'],
            }
        )
        if created:
            user.set_password('password123')
            user.save()
        
        sales_person, created = SalesPerson.objects.get_or_create(
            user=user,
            defaults={'employee_id': user_data['employee_id']}
        )
        sales_persons.append(sales_person)
        if created:
            print(f"Created sales person: {sales_person}")
    
    # Assign territories to sales persons
    if len(sales_persons) >= 3 and len(territories) >= 3:
        sales_persons[0].territory = territories[0]  # John -> Northeast
        sales_persons[0].save()
        sales_persons[1].territory = territories[2]  # Jane -> West Coast
        sales_persons[1].save()
        sales_persons[2].territory = territories[3]  # Mike -> Midwest
        sales_persons[2].save()
        print("Assigned territories to sales persons")
    
    # Create sample customers
    customers_data = [
        {
            'customer_name': 'ABC Corporation',
            'contact_person': 'Alice Brown',
            'contact_phone': '555-0101',
            'contact_email': 'alice@abc-corp.com',
            'company_address': '123 Business St\nNew York, NY 10001',
            'territory': territories[0] if territories else None,  # Northeast
            'sales_person': sales_persons[0]
        },
        {
            'customer_name': 'XYZ Industries',
            'contact_person': 'Bob Wilson',
            'contact_phone': '555-0202',
            'contact_email': 'bob@xyz-industries.com',
            'company_address': '456 Industrial Ave\nLos Angeles, CA 90210',
            'territory': territories[2] if len(territories) > 2 else None,  # West Coast
            'sales_person': sales_persons[1]
        },
        {
            'customer_name': 'Tech Solutions Ltd',
            'contact_person': 'Carol Davis',
            'contact_phone': '555-0303',
            'contact_email': 'carol@techsolutions.com',
            'company_address': '789 Technology Blvd\nSeattle, WA 98101',
            'territory': territories[2] if len(territories) > 2 else None,  # West Coast
            'sales_person': sales_persons[0]
        },
        {
            'customer_name': 'Global Services Inc',
            'contact_person': 'David Miller',
            'contact_phone': '555-0404',
            'contact_email': 'david@globalservices.com',
            'company_address': '321 Service Road\nChicago, IL 60601',
            'territory': territories[3] if len(territories) > 3 else None,  # Midwest
            'sales_person': sales_persons[2]
        },
        {
            'customer_name': 'Future Dynamics',
            'contact_person': 'Eva Martinez',
            'contact_phone': '555-0505',
            'contact_email': 'eva@futuredynamics.com',
            'company_address': '654 Future Lane\nAustin, TX 78701',
            'territory': territories[4] if len(territories) > 4 else None,  # Southwest
            'sales_person': None  # Unassigned
        }
    ]
    
    for customer_data in customers_data:
        customer, created = Customer.objects.get_or_create(
            contact_email=customer_data['contact_email'],
            defaults=customer_data
        )
        if created:
            print(f"Created customer: {customer}")
    
    print("Sample data created successfully!")
    print("\nLogin credentials:")
    print("Admin: admin / admin123")
    print("Sales Users: john_sales, jane_sales, mike_sales / password123")

if __name__ == '__main__':
    create_sample_data()
