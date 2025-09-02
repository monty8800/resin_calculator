"""
表单定义

包含下列表单：
- CalculatorForm: 计算器输入表单，支持公制/英制输入，clean() 中将英制统一转换为公制存储
- ResinTypeForm: 树脂类型的增改表单
- ProjectTemplateForm: 项目模板的增改表单
- UserFeedbackForm: 用户反馈表单

注意：仅负责输入校验与字段渲染，不包含业务逻辑。
"""

from django import forms
from django.utils.translation import gettext_lazy as _
from decimal import Decimal
from .models import CalculationHistory, ProjectTemplate, ResinType, UserFeedback


class CalculatorForm(forms.Form):
    """树脂计算器表单"""
    UNIT_CHOICES = [
        ('metric', _('cm')),
        ('imperial', _('inches')),
    ]
    
    # 项目信息
    project_name = forms.CharField(
        label='Project Name',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Name your project (optional)'
        })
    )
    
    # 模板选择
    template = forms.ModelChoiceField(
        label='Template',
        queryset=ProjectTemplate.objects.filter(is_active=True),
        required=False,
        empty_label='Custom dimensions',
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'id': 'template-select'
        })
    )
    
    # 单位制
    unit_system = forms.ChoiceField(
        label='Unit System',
        choices=UNIT_CHOICES,
        initial='imperial',
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'id': 'unit-system'
        })
    )
    
    # 尺寸输入
    length = forms.DecimalField(
        label='Length',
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
        label='Width',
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
        label='Height',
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
        label='Resin Type',
        queryset=ResinType.objects.all(),
        required=True,
        empty_label=None,
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
        })
    )
    
    # 备注
    notes = forms.CharField(
        label='Notes',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'rows': 3,
            'placeholder': 'Add notes (optional)'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 设置默认选中第一个树脂类型
        if self.fields['resin_type'].queryset.exists():
            self.fields['resin_type'].initial = self.fields['resin_type'].queryset.first()
    
    def clean(self):
        cleaned_data = super().clean()
        unit_system = cleaned_data.get('unit_system')
        length = cleaned_data.get('length')
        width = cleaned_data.get('width')
        height = cleaned_data.get('height')
        
        # 将英制单位转换为公制单位进行存储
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
        fields = ['name', 'density', 'cost_per_ounce', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'density': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'step': '0.001'
            }),
            'cost_per_ounce': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'step': '0.0001'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 3
            }),
        }


class ProjectTemplateForm(forms.ModelForm):
    """项目模板表单"""
    class Meta:
        model = ProjectTemplate
        fields = ['name', 'template_type', 'unit_system', 'length', 'width', 'height', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Template name'
            }),
            'template_type': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'unit_system': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'length': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'step': '0.001',
                'placeholder': '0.000'
            }),
            'width': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'step': '0.001',
                'placeholder': '0.000'
            }),
            'height': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'step': '0.001',
                'placeholder': '0.000'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 3,
                'placeholder': 'Template description (optional)'
            }),
        }


class UserFeedbackForm(forms.Form):
    """用户反馈表单"""
    email = forms.EmailField(
        label='邮箱',
        max_length=254,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': '您的邮箱地址'
        })
    )
    
    subject = forms.CharField(
        label='主题',
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': '反馈主题'
        })
    )
    
    message = forms.CharField(
        label='消息内容',
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': '请详细描述您的问题或建议...',
            'rows': 6
        })
    )
    
    # 蜜罐字段 - 对用户隐藏，机器人可能会填写
    honeypot = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'style': 'display:none !important;',
            'tabindex': '-1',
            'autocomplete': 'off'
        })
    )
    
    def clean_honeypot(self):
        """验证蜜罐字段，如果有内容说明是机器人"""
        honeypot = self.cleaned_data.get('honeypot')
        if honeypot:
            raise forms.ValidationError('检测到自动提交，请重试')
        return honeypot
    
    def clean_message(self):
        """清理和验证消息内容"""
        message = self.cleaned_data.get('message')
        if not message:
            raise forms.ValidationError('消息内容不能为空')
        
        # 检查垃圾内容
        spam_keywords = ['viagra', 'casino', 'lottery', 'winner', 'click here', 'free money']
        message_lower = message.lower()
        
        for keyword in spam_keywords:
            if keyword in message_lower:
                raise forms.ValidationError('消息内容包含不当内容，请重新编写')
        
        # 检查重复字符
        if len(set(message)) < len(message) * 0.3:  # 如果唯一字符少于30%
            raise forms.ValidationError('消息内容异常，请提供有意义的反馈')
        
        return message.strip()
