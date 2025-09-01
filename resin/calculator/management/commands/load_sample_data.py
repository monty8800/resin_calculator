from django.core.management.base import BaseCommand
from decimal import Decimal
from resin.calculator.models import ResinType, ProjectTemplate


class Command(BaseCommand):
    help = '加载示例数据：树脂类型和项目模板'

    def handle(self, *args, **options):
        self.stdout.write('开始加载示例数据...')
        
        # 创建树脂类型
        resin_types_data = [
            {
                'name': '环氧树脂 (标准)',
                'density': Decimal('1.150'),
                'cost_per_gram': Decimal('0.0080'),
                'description': '通用环氧树脂，适合大多数项目，固化时间适中，透明度高'
            },
            {
                'name': 'UV树脂',
                'density': Decimal('1.050'),
                'cost_per_gram': Decimal('0.0120'),
                'description': 'UV光固化树脂，固化速度快，适合小件制作'
            },
            {
                'name': '聚氨酯树脂',
                'density': Decimal('1.200'),
                'cost_per_gram': Decimal('0.0100'),
                'description': '柔韧性好，耐冲击，适合需要一定弹性的项目'
            },
            {
                'name': '环氧树脂 (低粘度)',
                'density': Decimal('1.100'),
                'cost_per_gram': Decimal('0.0090'),
                'description': '低粘度配方，流动性好，适合精细模具和薄层浇注'
            },
            {
                'name': '环氧树脂 (高强度)',
                'density': Decimal('1.250'),
                'cost_per_gram': Decimal('0.0110'),
                'description': '高强度配方，硬度高，适合承重结构件'
            }
        ]
        
        for data in resin_types_data:
            resin_type, created = ResinType.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            if created:
                self.stdout.write(f'✓ 创建树脂类型: {resin_type.name}')
            else:
                self.stdout.write(f'- 树脂类型已存在: {resin_type.name}')
        
        # 创建项目模板
        templates_data = [
            # 书签模板
            {
                'name': '标准书签',
                'template_type': 'bookmark',
                'length': Decimal('15.000'),
                'width': Decimal('5.000'),
                'height': Decimal('0.300'),
                'description': '标准尺寸书签，适合大多数书籍'
            },
            {
                'name': '宽版书签',
                'template_type': 'bookmark',
                'length': Decimal('18.000'),
                'width': Decimal('6.000'),
                'height': Decimal('0.400'),
                'description': '加宽设计，可容纳更多装饰元素'
            },
            {
                'name': '迷你书签',
                'template_type': 'bookmark',
                'length': Decimal('12.000'),
                'width': Decimal('4.000'),
                'height': Decimal('0.250'),
                'description': '小巧设计，适合口袋书'
            },
            
            # 首饰模板
            {
                'name': '圆形吊坠',
                'template_type': 'jewelry',
                'length': Decimal('3.000'),
                'width': Decimal('3.000'),
                'height': Decimal('0.800'),
                'description': '经典圆形吊坠，直径3cm'
            },
            {
                'name': '方形吊坠',
                'template_type': 'jewelry',
                'length': Decimal('2.500'),
                'width': Decimal('2.500'),
                'height': Decimal('0.600'),
                'description': '方形设计，现代简约风格'
            },
            {
                'name': '水滴形吊坠',
                'template_type': 'jewelry',
                'length': Decimal('4.000'),
                'width': Decimal('2.500'),
                'height': Decimal('0.700'),
                'description': '优雅水滴造型'
            },
            {
                'name': '戒指 (宽版)',
                'template_type': 'jewelry',
                'length': Decimal('2.000'),
                'width': Decimal('2.000'),
                'height': Decimal('1.000'),
                'description': '宽版戒指设计'
            },
            {
                'name': '耳环 (单只)',
                'template_type': 'jewelry',
                'length': Decimal('1.500'),
                'width': Decimal('1.500'),
                'height': Decimal('0.500'),
                'description': '小巧耳环，计算单只用量'
            },
            
            # 杯垫模板
            {
                'name': '圆形杯垫',
                'template_type': 'coaster',
                'length': Decimal('10.000'),
                'width': Decimal('10.000'),
                'height': Decimal('0.800'),
                'description': '标准圆形杯垫，直径10cm'
            },
            {
                'name': '方形杯垫',
                'template_type': 'coaster',
                'length': Decimal('9.000'),
                'width': Decimal('9.000'),
                'height': Decimal('0.600'),
                'description': '方形杯垫，9x9cm'
            },
            {
                'name': '六边形杯垫',
                'template_type': 'coaster',
                'length': Decimal('10.000'),
                'width': Decimal('8.660'),
                'height': Decimal('0.700'),
                'description': '六边形设计，独特造型'
            },
            {
                'name': '大号杯垫',
                'template_type': 'coaster',
                'length': Decimal('12.000'),
                'width': Decimal('12.000'),
                'height': Decimal('1.000'),
                'description': '大号杯垫，适合马克杯'
            },
            
            # 钥匙扣模板
            {
                'name': '圆形钥匙扣',
                'template_type': 'keychain',
                'length': Decimal('4.000'),
                'width': Decimal('4.000'),
                'height': Decimal('0.600'),
                'description': '圆形钥匙扣，直径4cm'
            },
            {
                'name': '方形钥匙扣',
                'template_type': 'keychain',
                'length': Decimal('3.500'),
                'width': Decimal('3.500'),
                'height': Decimal('0.500'),
                'description': '方形钥匙扣'
            },
            {
                'name': '心形钥匙扣',
                'template_type': 'keychain',
                'length': Decimal('4.000'),
                'width': Decimal('3.500'),
                'height': Decimal('0.600'),
                'description': '心形设计，情侣款'
            },
            {
                'name': '长方形钥匙扣',
                'template_type': 'keychain',
                'length': Decimal('5.000'),
                'width': Decimal('3.000'),
                'height': Decimal('0.400'),
                'description': '长方形设计，可加文字'
            },
            
            # 吊坠模板
            {
                'name': '大号圆形吊坠',
                'template_type': 'pendant',
                'length': Decimal('5.000'),
                'width': Decimal('5.000'),
                'height': Decimal('1.000'),
                'description': '大号圆形吊坠，直径5cm'
            },
            {
                'name': '椭圆形吊坠',
                'template_type': 'pendant',
                'length': Decimal('4.500'),
                'width': Decimal('3.000'),
                'height': Decimal('0.800'),
                'description': '椭圆形设计'
            },
            {
                'name': '星形吊坠',
                'template_type': 'pendant',
                'length': Decimal('4.000'),
                'width': Decimal('4.000'),
                'height': Decimal('0.700'),
                'description': '五角星造型'
            }
        ]
        
        for data in templates_data:
            template, created = ProjectTemplate.objects.get_or_create(
                name=data['name'],
                template_type=data['template_type'],
                defaults=data
            )
            if created:
                self.stdout.write(f'✓ 创建项目模板: {template.name}')
            else:
                self.stdout.write(f'- 项目模板已存在: {template.name}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n示例数据加载完成！\n'
                f'- 树脂类型: {ResinType.objects.count()} 个\n'
                f'- 项目模板: {ProjectTemplate.objects.count()} 个'
            )
        )
