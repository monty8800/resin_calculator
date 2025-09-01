from django import forms
from decimal import Decimal
from .models import ResinType, ProjectTemplate, CalculationHistory


class CalculatorForm(forms.Form):
    """树脂计算器表单"""
    UNIT_CHOICES = [
        ('metric', '公制 (厘米)'),
        ('imperial', '英制 (英寸)'),
    ]
    
    # 项目信息
    project_name = forms.CharField(
        label='项目名称',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': '为您的项目命名（可选）'
        })
    )
    
    # 模板选择
    template = forms.ModelChoiceField(
        label='选择模板',
        queryset=ProjectTemplate.objects.filter(is_active=True),
        required=False,
        empty_label='自定义尺寸',
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'id': 'template-select'
        })
    )
    
    # 单位制
    unit_system = forms.ChoiceField(
        label='单位制',
        choices=UNIT_CHOICES,
        initial='metric',
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'id': 'unit-system'
        })
    )
    
    # 尺寸输入
    length = forms.DecimalField(
        label='长度',
        min_value=Decimal('0.001'),
        max_digits=8,
        decimal_places=3,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'step': '0.001',
            'placeholder': '0.000',
            'id': 'length-input'
        })
    )
    
    width = forms.DecimalField(
        label='宽度',
        min_value=Decimal('0.001'),
        max_digits=8,
        decimal_places=3,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'step': '0.001',
            'placeholder': '0.000',
            'id': 'width-input'
        })
    )
    
    height = forms.DecimalField(
        label='高度',
        min_value=Decimal('0.001'),
        max_digits=8,
        decimal_places=3,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'step': '0.001',
            'placeholder': '0.000',
            'id': 'height-input'
        })
    )
    
    # 树脂类型
    resin_type = forms.ModelChoiceField(
        label='树脂类型',
        queryset=ResinType.objects.all(),
        required=False,
        empty_label='选择树脂类型（可选）',
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
        })
    )
    
    # 备注
    notes = forms.CharField(
        label='备注',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'rows': 3,
            'placeholder': '添加备注信息（可选）'
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        unit_system = cleaned_data.get('unit_system')
        length = cleaned_data.get('length')
        width = cleaned_data.get('width')
        height = cleaned_data.get('height')
        
        # 如果是英制单位，转换为公制进行存储
        if unit_system == 'imperial' and all([length, width, height]):
            # 1英寸 = 2.54厘米
            cleaned_data['length'] = length * Decimal('2.54')
            cleaned_data['width'] = width * Decimal('2.54')
            cleaned_data['height'] = height * Decimal('2.54')
        
        return cleaned_data


class ResinTypeForm(forms.ModelForm):
    """树脂类型表单"""
    class Meta:
        model = ResinType
        fields = ['name', 'density', 'cost_per_gram', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'density': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'step': '0.001'
            }),
            'cost_per_gram': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'step': '0.0001'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 3
            }),
        }
