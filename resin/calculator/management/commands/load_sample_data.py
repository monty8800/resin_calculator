from django.core.management.base import BaseCommand
from decimal import Decimal
from resin.calculator.models import ResinType, ProjectTemplate


class Command(BaseCommand):
    help = 'Load sample data: resin types and project templates'

    def handle(self, *args, **options):
        self.stdout.write('Loading sample data...')
        
        # Create resin types
        resin_types = [
            {
                'name': 'Epoxy Resin (Standard)',
                'density': Decimal('1.150'),
                'cost_per_gram': Decimal('0.015'),
                'description': 'Most commonly used epoxy resin, suitable for most craft projects with moderate cure time and high transparency.'
            },
            {
                'name': 'UV Resin',
                'density': Decimal('1.050'),
                'cost_per_gram': Decimal('0.025'),
                'description': 'UV-curing resin with fast cure time, perfect for small detailed projects and surface treatments.'
            },
            {
                'name': 'Epoxy Resin (Fast Cure)',
                'density': Decimal('1.120'),
                'cost_per_gram': Decimal('0.020'),
                'description': 'Fast-curing epoxy resin suitable for quick projects with shorter working time.'
            },
            {
                'name': 'Epoxy Resin (Slow Cure)',
                'density': Decimal('1.180'),
                'cost_per_gram': Decimal('0.018'),
                'description': 'Slow-curing epoxy resin with extended working time, ideal for large complex projects with fewer bubbles.'
            },
            {
                'name': 'Polyurethane Resin',
                'density': Decimal('1.200'),
                'cost_per_gram': Decimal('0.030'),
                'description': 'Flexible polyurethane resin suitable for projects requiring some elasticity.'
            }
        ]
        
        for data in resin_types:
            resin_type, created = ResinType.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(f'Created resin type: {resin_type.name}')
            else:
                self.stdout.write(f'- Resin type already exists: {resin_type.name}')
        
        # Create project templates
        templates = [
            # Bookmark templates
            {
                'name': 'Classic Bookmark',
                'template_type': 'bookmark',
                'length': Decimal('15.0'),
                'width': Decimal('5.0'),
                'height': Decimal('0.3'),
                'description': 'Standard sized bookmark suitable for most books.'
            },
            {
                'name': 'Wide Bookmark',
                'template_type': 'bookmark',
                'length': Decimal('18.0'),
                'width': Decimal('6.0'),
                'height': Decimal('0.4'),
                'description': 'Wider bookmark design that can accommodate more decorative elements.'
            },
            {
                'name': 'Mini Bookmark',
                'template_type': 'bookmark',
                'length': Decimal('12.0'),
                'width': Decimal('4.0'),
                'height': Decimal('0.2'),
                'description': 'Compact bookmark perfect for pocket books or notebooks.'
            },
            
            # Jewelry templates
            {
                'name': 'Round Pendant',
                'template_type': 'jewelry',
                'length': Decimal('3.0'),
                'width': Decimal('3.0'),
                'height': Decimal('0.8'),
                'description': 'Classic round pendant perfect for necklaces or bracelet charms.'
            },
            {
                'name': 'Square Earrings',
                'template_type': 'jewelry',
                'length': Decimal('2.5'),
                'width': Decimal('2.5'),
                'height': Decimal('0.5'),
                'description': 'Modern square earring design with sleek minimalist style.'
            },
            {
                'name': 'Rectangle Brooch',
                'template_type': 'jewelry',
                'length': Decimal('4.0'),
                'width': Decimal('2.0'),
                'height': Decimal('0.6'),
                'description': 'Elegant rectangular brooch suitable for formal occasions.'
            },
            {
                'name': 'Heart Pendant',
                'template_type': 'jewelry',
                'length': Decimal('2.8'),
                'width': Decimal('2.8'),
                'height': Decimal('0.7'),
                'description': 'Romantic heart-shaped pendant design, perfect for couples or keepsakes.'
            },
            {
                'name': 'Small Earring (Single)',
                'template_type': 'jewelry',
                'length': Decimal('1.500'),
                'width': Decimal('1.500'),
                'height': Decimal('0.500'),
                'description': 'Small earring, calculated for single piece usage'
            },
            
            # Coaster templates
            {
                'name': 'Round Coaster',
                'template_type': 'coaster',
                'length': Decimal('10.0'),
                'width': Decimal('10.0'),
                'height': Decimal('0.8'),
                'description': 'Standard round coaster suitable for most cups and mugs.'
            },
            {
                'name': 'Square Coaster',
                'template_type': 'coaster',
                'length': Decimal('10.0'),
                'width': Decimal('10.0'),
                'height': Decimal('0.8'),
                'description': 'Modern square coaster design with clean and elegant look.'
            },
            {
                'name': 'Hexagon Coaster',
                'template_type': 'coaster',
                'length': Decimal('11.0'),
                'width': Decimal('9.5'),
                'height': Decimal('0.9'),
                'description': 'Unique hexagonal coaster with strong geometric appeal.'
            },
            {
                'name': 'Large Coaster',
                'template_type': 'coaster',
                'length': Decimal('12.000'),
                'width': Decimal('12.000'),
                'height': Decimal('1.000'),
                'description': 'Large coaster suitable for mugs'
            },
            
            # Keychain templates
            {
                'name': 'Round Keychain',
                'template_type': 'keychain',
                'length': Decimal('4.0'),
                'width': Decimal('4.0'),
                'height': Decimal('0.6'),
                'description': 'Classic round keychain, easy to carry and use.'
            },
            {
                'name': 'Square Keychain',
                'template_type': 'keychain',
                'length': Decimal('3.5'),
                'width': Decimal('3.5'),
                'height': Decimal('0.5'),
                'description': 'Minimalist square keychain design with modern appeal.'
            },
            {
                'name': 'Rectangle Keychain',
                'template_type': 'keychain',
                'length': Decimal('5.0'),
                'width': Decimal('3.0'),
                'height': Decimal('0.4'),
                'description': 'Rectangular keychain perfect for adding text or patterns.'
            },
            
            # Pendant templates
            {
                'name': 'Teardrop Pendant',
                'template_type': 'pendant',
                'length': Decimal('3.5'),
                'width': Decimal('2.5'),
                'height': Decimal('1.0'),
                'description': 'Elegant teardrop pendant perfect for earrings or necklaces.'
            },
            {
                'name': 'Oval Pendant',
                'template_type': 'pendant',
                'length': Decimal('4.0'),
                'width': Decimal('2.8'),
                'height': Decimal('0.8'),
                'description': 'Classic oval pendant with versatile and fashionable design.'
            },
            {
                'name': 'Diamond Pendant',
                'template_type': 'pendant',
                'length': Decimal('3.2'),
                'width': Decimal('3.2'),
                'height': Decimal('0.9'),
                'description': 'Unique diamond-shaped pendant with strong geometric appeal.'
            },
        ]
        
        for data in templates:
            template, created = ProjectTemplate.objects.get_or_create(
                name=data['name'],
                template_type=data['template_type'],
                defaults=data
            )
            if created:
                self.stdout.write(f'Created project template: {template.name}')
            else:
                self.stdout.write(f'- Project template already exists: {template.name}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nSample data loading completed!\n'
                f'- Resin types: {ResinType.objects.count()}\n'
                f'- Project templates: {ProjectTemplate.objects.count()}'
            )
        )
