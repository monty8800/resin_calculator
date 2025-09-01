from django.core.management.base import BaseCommand
from decimal import Decimal
from resin.calculator.models import ResinType, ProjectTemplate


class Command(BaseCommand):
    help = '加载示例数据：树脂类型和项目模板'

    def handle(self, *args, **options):
        self.stdout.write('正在加载示例数据...')
        
        # 创建树脂类型
        resin_types = [
            {
                'name': '环氧树脂（标准型）',
                'density': Decimal('1.150'),
                'cost_per_gram': Decimal('0.015'),
                'description': '最常用的环氧树脂，适合大多数手工项目，固化时间适中，透明度高。'
            },
            {
                'name': 'UV树脂',
                'density': Decimal('1.050'),
                'cost_per_gram': Decimal('0.025'),
                'description': 'UV固化树脂，固化速度快，适合小型精细项目和表面处理。'
            },
            {
                'name': '环氧树脂（快速固化）',
                'density': Decimal('1.120'),
                'cost_per_gram': Decimal('0.020'),
                'description': '快速固化的环氧树脂，适合快速项目，操作时间较短。'
            },
            {
                'name': '环氧树脂（慢速固化）',
                'density': Decimal('1.180'),
                'cost_per_gram': Decimal('0.018'),
                'description': '慢速固化的环氧树脂，操作时间长，适合大型复杂项目，气泡较少。'
            },
            {
                'name': '聚氨酯树脂',
                'density': Decimal('1.200'),
                'cost_per_gram': Decimal('0.030'),
                'description': '柔性聚氨酯树脂，适合需要一定弹性的项目。'
            }
        ]
        
        for data in resin_types:
            resin_type, created = ResinType.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(f'已创建树脂类型：{resin_type.name}')
            else:
                self.stdout.write(f'- 树脂类型已存在：{resin_type.name}')
        
        # 创建项目模板
        templates = [
            # 书签模板
            {
                'name': '经典书签',
                'template_type': 'bookmark',
                'length': Decimal('15.0'),
                'width': Decimal('5.0'),
                'height': Decimal('0.3'),
                'description': '标准尺寸书签，适合大多数书籍。'
            },
            {
                'name': '宽版书签',
                'template_type': 'bookmark',
                'length': Decimal('18.0'),
                'width': Decimal('6.0'),
                'height': Decimal('0.4'),
                'description': '更宽的书签设计，可以容纳更多装饰元素。'
            },
            {
                'name': '迷你书签',
                'template_type': 'bookmark',
                'length': Decimal('12.0'),
                'width': Decimal('4.0'),
                'height': Decimal('0.2'),
                'description': '紧凑型书签，适合口袋书或笔记本。'
            },
            
            # 首饰模板
            {
                'name': '圆形吊坠',
                'template_type': 'jewelry',
                'length': Decimal('3.0'),
                'width': Decimal('3.0'),
                'height': Decimal('0.8'),
                'description': '经典圆形吊坠，适合项链或手链挂饰。'
            },
            {
                'name': '方形耳环',
                'template_type': 'jewelry',
                'length': Decimal('2.5'),
                'width': Decimal('2.5'),
                'height': Decimal('0.5'),
                'description': '现代方形耳环设计，简约时尚风格。'
            },
            {
                'name': '长方形胸针',
                'template_type': 'jewelry',
                'length': Decimal('4.0'),
                'width': Decimal('2.0'),
                'height': Decimal('0.6'),
                'description': '优雅的长方形胸针，适合正式场合。'
            },
            {
                'name': '心形吊坠',
                'template_type': 'jewelry',
                'length': Decimal('2.8'),
                'width': Decimal('2.8'),
                'height': Decimal('0.7'),
                'description': '浪漫的心形吊坠设计，适合情侣或纪念品。'
            },
            {
                'name': '小型耳环（单只）',
                'template_type': 'jewelry',
                'length': Decimal('1.500'),
                'width': Decimal('1.500'),
                'height': Decimal('0.500'),
                'description': '小型耳环，按单只计算用量'
            },
            
            # 杯垫模板
            {
                'name': '圆形杯垫',
                'template_type': 'coaster',
                'length': Decimal('10.0'),
                'width': Decimal('10.0'),
                'height': Decimal('0.8'),
                'description': '标准圆形杯垫，适合大多数杯子和马克杯。'
            },
            {
                'name': '方形杯垫',
                'template_type': 'coaster',
                'length': Decimal('10.0'),
                'width': Decimal('10.0'),
                'height': Decimal('0.8'),
                'description': '现代方形杯垫设计，简洁优雅。'
            },
            {
                'name': '六边形杯垫',
                'template_type': 'coaster',
                'length': Decimal('11.0'),
                'width': Decimal('9.5'),
                'height': Decimal('0.9'),
                'description': '独特的六边形杯垫，几何感强烈。'
            },
            {
                'name': '大型杯垫',
                'template_type': 'coaster',
                'length': Decimal('12.000'),
                'width': Decimal('12.000'),
                'height': Decimal('1.000'),
                'description': '大型杯垫，适合马克杯'
            },
            
            # 钥匙扣模板
            {
                'name': '圆形钥匙扣',
                'template_type': 'keychain',
                'length': Decimal('4.0'),
                'width': Decimal('4.0'),
                'height': Decimal('0.6'),
                'description': '经典圆形钥匙扣，便于携带和使用。'
            },
            {
                'name': '方形钥匙扣',
                'template_type': 'keychain',
                'length': Decimal('3.5'),
                'width': Decimal('3.5'),
                'height': Decimal('0.5'),
                'description': '极简方形钥匙扣设计，现代感十足。'
            },
            {
                'name': '长方形钥匙扣',
                'template_type': 'keychain',
                'length': Decimal('5.0'),
                'width': Decimal('3.0'),
                'height': Decimal('0.4'),
                'description': '长方形钥匙扣，适合添加文字或图案。'
            },
            
            # 吊坠模板
            {
                'name': '水滴形吊坠',
                'template_type': 'pendant',
                'length': Decimal('3.5'),
                'width': Decimal('2.5'),
                'height': Decimal('1.0'),
                'description': '优雅的水滴形吊坠，适合耳环或项链。'
            },
            {
                'name': '椭圆形吊坠',
                'template_type': 'pendant',
                'length': Decimal('4.0'),
                'width': Decimal('2.8'),
                'height': Decimal('0.8'),
                'description': '经典椭圆形吊坠，设计百搭时尚。'
            },
            {
                'name': '菱形吊坠',
                'template_type': 'pendant',
                'length': Decimal('3.2'),
                'width': Decimal('3.2'),
                'height': Decimal('0.9'),
                'description': '独特的菱形吊坠，几何感强烈。'
            },
        ]
        
        for data in templates:
            template, created = ProjectTemplate.objects.get_or_create(
                name=data['name'],
                template_type=data['template_type'],
                defaults=data
            )
            if created:
                self.stdout.write(f'已创建项目模板：{template.name}')
            else:
                self.stdout.write(f'- 项目模板已存在：{template.name}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n示例数据加载完成！\n'
                f'- 树脂类型：{ResinType.objects.count()}\n'
                f'- 项目模板：{ProjectTemplate.objects.count()}'
            )
        )
