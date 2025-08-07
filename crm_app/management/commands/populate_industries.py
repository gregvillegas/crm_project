from django.core.management.base import BaseCommand
from crm_app.models import Industry


class Command(BaseCommand):
    help = 'Populate the database with sample industries'

    def handle(self, *args, **options):
        industries_data = [
            {'name': 'Technology', 'sector': 'Technology', 'description': 'Companies involved in software, hardware, and IT services'},
            {'name': 'Healthcare', 'sector': 'Healthcare', 'description': 'Medical services, pharmaceuticals, and health technology'},
            {'name': 'Finance', 'sector': 'Financial Services', 'description': 'Banking, insurance, investment, and financial technology'},
            {'name': 'Manufacturing', 'sector': 'Manufacturing', 'description': 'Production of goods and industrial equipment'},
            {'name': 'Retail', 'sector': 'Retail', 'description': 'Consumer goods and retail services'},
            {'name': 'Education', 'sector': 'Education', 'description': 'Educational institutions and educational technology'},
            {'name': 'Real Estate', 'sector': 'Real Estate', 'description': 'Property development, management, and real estate services'},
            {'name': 'Construction', 'sector': 'Construction', 'description': 'Building construction and infrastructure development'},
            {'name': 'Automotive', 'sector': 'Automotive', 'description': 'Vehicle manufacturing and automotive services'},
            {'name': 'Energy', 'sector': 'Energy', 'description': 'Oil, gas, renewable energy, and utilities'},
            {'name': 'Food & Beverage', 'sector': 'Food & Beverage', 'description': 'Food production, restaurants, and beverage companies'},
            {'name': 'Telecommunications', 'sector': 'Telecommunications', 'description': 'Communication services and network infrastructure'},
            {'name': 'Transportation', 'sector': 'Transportation', 'description': 'Logistics, shipping, and transportation services'},
            {'name': 'Agriculture', 'sector': 'Agriculture', 'description': 'Farming, agricultural products, and agtech'},
            {'name': 'Entertainment', 'sector': 'Entertainment', 'description': 'Media, gaming, sports, and entertainment services'},
        ]

        created_count = 0
        updated_count = 0

        for industry_data in industries_data:
            industry, created = Industry.objects.get_or_create(
                name=industry_data['name'],
                defaults={
                    'sector': industry_data['sector'],
                    'description': industry_data['description']
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created industry: {industry.name}')
                )
            else:
                # Update existing industry if data has changed
                if (industry.sector != industry_data['sector'] or 
                    industry.description != industry_data['description']):
                    industry.sector = industry_data['sector']
                    industry.description = industry_data['description']
                    industry.save()
                    updated_count += 1
                    self.stdout.write(
                        self.style.WARNING(f'Updated industry: {industry.name}')
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully processed industries: {created_count} created, {updated_count} updated'
            )
        )
