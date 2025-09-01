"""
表单定义

包含下列表单：
- CalculatorForm: 计算器输入表单，支持公制/英制输入，clean() 中将英制统一转换为公制存储
- ResinTypeForm: 树脂类型的增改表单
- ProjectTemplateForm: 项目模板的增改表单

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
        ('imperial', 'inches'),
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


class UserFeedbackForm(forms.ModelForm):
    """用户反馈表单"""
    
    class Meta:
        model = UserFeedback
        fields = ['email', 'subject', 'feedback_type', 'description', 
                 'steps_to_reproduce', 'expected_behavior', 'actual_behavior']
        
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'your.email@example.com'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Brief description of your feedback'
            }),
            'feedback_type': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 4,
                'placeholder': 'Please provide detailed information about your feedback...'
            }),
            'steps_to_reproduce': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 3,
                'placeholder': 'Step 1: ...\nStep 2: ...\nStep 3: ...'
            }),
            'expected_behavior': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 2,
                'placeholder': 'What did you expect to happen?'
            }),
            'actual_behavior': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'rows': 2,
                'placeholder': 'What actually happened?'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # 如果用户已登录，预填邮箱并设为只读
        if self.user and self.user.is_authenticated:
            self.fields['email'].initial = self.user.email
            if self.user.email:
                self.fields['email'].widget.attrs['readonly'] = True
                self.fields['email'].help_text = "Using your account email"
    
    def save(self, commit=True):
        feedback = super().save(commit=False)
        
        # 设置用户关联
        if self.user and self.user.is_authenticated:
            feedback.user = self.user
        
        if commit:
            feedback.save()
        return feedback
