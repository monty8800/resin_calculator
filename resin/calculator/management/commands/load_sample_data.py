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
                'cost_per_ounce': Decimal('0.425'),
                'description': 'Most commonly used epoxy resin, suitable for most craft projects, moderate curing time, high transparency.'
            },
            {
                'name': 'UV Resin',
                'density': Decimal('1.050'),
                'cost_per_ounce': Decimal('0.708'),
                'description': 'UV-curing resin, fast curing speed, suitable for small delicate projects and surface treatment.'
            },
            {
                'name': 'Epoxy Resin (Fast Curing)',
                'density': Decimal('1.120'),
                'cost_per_ounce': Decimal('0.567'),
                'description': 'Fast-curing epoxy resin, suitable for quick projects, shorter working time.'
            },
            {
                'name': 'Epoxy Resin (Slow Curing)',
                'density': Decimal('1.180'),
                'cost_per_ounce': Decimal('0.510'),
                'description': 'Slow-curing epoxy resin, long working time, suitable for large complex projects, fewer bubbles.'
            },
            {
                'name': 'Polyurethane Resin',
                'density': Decimal('1.200'),
                'cost_per_ounce': Decimal('0.850'),
                'description': 'Flexible polyurethane resin, suitable for projects requiring elasticity.'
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
                'unit_system': 'metric',
                'length': Decimal('15.0'),
                'width': Decimal('5.0'),
                'height': Decimal('0.3'),
                'description': 'Standard size bookmark, suitable for most books.'
            },
            {
                'name': 'Wide Bookmark',
                'template_type': 'bookmark',
                'unit_system': 'metric',
                'length': Decimal('18.0'),
                'width': Decimal('6.0'),
                'height': Decimal('0.4'),
                'description': 'Wider bookmark design, can accommodate more decorative elements.'
            },
            {
                'name': 'Mini Bookmark',
                'template_type': 'bookmark',
                'unit_system': 'metric',
                'length': Decimal('12.0'),
                'width': Decimal('4.0'),
                'height': Decimal('0.2'),
                'description': 'Compact bookmark, suitable for pocket books or notebooks.'
            },
            
            # Jewelry templates
            {
                'name': 'Round Pendant',
                'template_type': 'jewelry',
                'unit_system': 'metric',
                'length': Decimal('3.0'),
                'width': Decimal('3.0'),
                'height': Decimal('0.8'),
                'description': 'Classic round pendant, suitable for necklaces or bracelets.'
            },
            {
                'name': 'Square Earrings',
                'template_type': 'jewelry',
                'unit_system': 'metric',
                'length': Decimal('2.5'),
                'width': Decimal('2.5'),
                'height': Decimal('0.5'),
                'description': 'Modern square earring design, minimalist and stylish.'
            },
            {
                'name': 'Rectangular Brooch',
                'template_type': 'jewelry',
                'unit_system': 'metric',
                'length': Decimal('4.0'),
                'width': Decimal('2.0'),
                'height': Decimal('0.6'),
                'description': 'Elegant rectangular brooch, suitable for formal occasions.'
            },
            {
                'name': 'Heart Pendant',
                'template_type': 'jewelry',
                'unit_system': 'metric',
                'length': Decimal('2.8'),
                'width': Decimal('2.8'),
                'height': Decimal('0.7'),
                'description': 'Romantic heart pendant design, suitable for couples or keepsakes.'
            },
            {
                'name': 'Small Earring (Single)',
                'template_type': 'jewelry',
                'unit_system': 'metric',
                'length': Decimal('1.500'),
                'width': Decimal('1.500'),
                'height': Decimal('0.500'),
                'description': 'Small earring, calculated by single piece for material usage.'
            },
            
            # Coaster templates
            {
                'name': 'Round Coaster',
                'template_type': 'coaster',
                'unit_system': 'metric',
                'length': Decimal('10.0'),
                'width': Decimal('10.0'),
                'height': Decimal('0.8'),
                'description': 'Standard round coaster, suitable for most cups and mugs.'
            },
            {
                'name': 'Square Coaster',
                'template_type': 'coaster',
                'unit_system': 'metric',
                'length': Decimal('10.0'),
                'width': Decimal('10.0'),
                'height': Decimal('0.8'),
                'description': 'Modern square coaster design, clean and elegant.'
            },
            {
                'name': 'Hexagonal Coaster',
                'template_type': 'coaster',
                'unit_system': 'metric',
                'length': Decimal('11.0'),
                'width': Decimal('9.5'),
                'height': Decimal('0.9'),
                'description': 'Unique hexagonal coaster with strong geometric appeal.'
            },
            {
                'name': 'Large Coaster',
                'template_type': 'coaster',
                'unit_system': 'metric',
                'length': Decimal('12.000'),
                'width': Decimal('12.000'),
                'height': Decimal('1.000'),
                'description': 'Large coaster, suitable for mugs.'
            },
            
            # Keychain templates
            {
                'name': 'Round Keychain',
                'template_type': 'keychain',
                'unit_system': 'metric',
                'length': Decimal('4.0'),
                'width': Decimal('4.0'),
                'height': Decimal('0.6'),
                'description': 'Classic round keychain, easy to carry and use.'
            },
            {
                'name': 'Square Keychain',
                'template_type': 'keychain',
                'unit_system': 'metric',
                'length': Decimal('3.5'),
                'width': Decimal('3.5'),
                'height': Decimal('0.5'),
                'description': 'Minimalist square keychain design with modern appeal.'
            },
            {
                'name': 'Rectangular Keychain',
                'template_type': 'keychain',
                'unit_system': 'metric',
                'length': Decimal('5.0'),
                'width': Decimal('3.0'),
                'height': Decimal('0.4'),
                'description': 'Rectangular keychain, suitable for adding text or patterns.'
            },
            
            # Pendant templates
            {
                'name': 'Teardrop Pendant',
                'template_type': 'pendant',
                'unit_system': 'metric',
                'length': Decimal('3.5'),
                'width': Decimal('2.5'),
                'height': Decimal('1.0'),
                'description': 'Elegant teardrop pendant, suitable for earrings or necklaces.'
            },
            {
                'name': 'Oval Pendant',
                'template_type': 'pendant',
                'unit_system': 'metric',
                'length': Decimal('4.0'),
                'width': Decimal('2.8'),
                'height': Decimal('0.8'),
                'description': 'Classic oval pendant design, versatile and fashionable.'
            },
            {
                'name': 'Diamond Pendant',
                'template_type': 'pendant',
                'unit_system': 'metric',
                'length': Decimal('3.2'),
                'width': Decimal('3.2'),
                'height': Decimal('0.9'),
                'description': 'Unique diamond pendant with strong geometric appeal.'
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
