from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from decimal import Decimal

User = get_user_model()


class ResinType(models.Model):
    """树脂类型模型"""
    name = models.CharField('名称', max_length=100)
    density = models.DecimalField('密度 (g/cm³)', max_digits=5, decimal_places=3, 
                                validators=[MinValueValidator(Decimal('0.001'))])
    cost_per_gram = models.DecimalField('每克成本', max_digits=10, decimal_places=4, 
                                      validators=[MinValueValidator(Decimal('0.0001'))], 
                                      null=True, blank=True)
    description = models.TextField('描述', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        verbose_name = '树脂类型'
        verbose_name_plural = '树脂类型'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class ProjectTemplate(models.Model):
    """项目模板模型"""
    TEMPLATE_TYPES = [
        ('bookmark', '书签'),
        ('jewelry', '首饰'),
        ('coaster', '杯垫'),
        ('keychain', '钥匙扣'),
        ('pendant', '吊坠'),
        ('custom', '自定义'),
    ]
    
    name = models.CharField('模板名称', max_length=100)
    template_type = models.CharField('模板类型', max_length=20, choices=TEMPLATE_TYPES)
    length = models.DecimalField('长度 (cm)', max_digits=8, decimal_places=3, 
                               validators=[MinValueValidator(Decimal('0.001'))])
    width = models.DecimalField('宽度 (cm)', max_digits=8, decimal_places=3, 
                              validators=[MinValueValidator(Decimal('0.001'))])
    height = models.DecimalField('高度 (cm)', max_digits=8, decimal_places=3, 
                               validators=[MinValueValidator(Decimal('0.001'))])
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        verbose_name = '项目模板'
        verbose_name_plural = '项目模板'
        ordering = ['template_type', 'name']
    
    def __str__(self):
        return f"{self.get_template_type_display()} - {self.name}"
    
    @property
    def volume_cm3(self):
        """计算体积 (立方厘米)"""
        return self.length * self.width * self.height
    
    @property
    def volume_ml(self):
        """计算体积 (毫升)"""
        return self.volume_cm3


class CalculationHistory(models.Model):
    """计算历史记录模型"""
    UNIT_CHOICES = [
        ('metric', '公制'),
        ('imperial', '英制'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, 
                           verbose_name='用户')
    session_key = models.CharField('会话标识', max_length=40, null=True, blank=True)
    
    # 项目信息
    project_name = models.CharField('项目名称', max_length=200, blank=True)
    template = models.ForeignKey(ProjectTemplate, on_delete=models.SET_NULL, 
                               null=True, blank=True, verbose_name='使用模板')
    
    # 尺寸信息
    length = models.DecimalField('长度', max_digits=8, decimal_places=3)
    width = models.DecimalField('宽度', max_digits=8, decimal_places=3)
    height = models.DecimalField('高度', max_digits=8, decimal_places=3)
    unit_system = models.CharField('单位制', max_length=10, choices=UNIT_CHOICES, default='metric')
    
    # 树脂信息
    resin_type = models.ForeignKey(ResinType, on_delete=models.SET_NULL, 
                                 null=True, blank=True, verbose_name='树脂类型')
    
    # 计算结果
    volume_cm3 = models.DecimalField('体积 (cm³)', max_digits=12, decimal_places=3)
    volume_ml = models.DecimalField('体积 (ml)', max_digits=12, decimal_places=3)
    weight_grams = models.DecimalField('重量 (g)', max_digits=12, decimal_places=3, 
                                     null=True, blank=True)
    estimated_cost = models.DecimalField('预估成本', max_digits=12, decimal_places=4, 
                                       null=True, blank=True)
    
    # 元数据
    created_at = models.DateTimeField('计算时间', auto_now_add=True)
    notes = models.TextField('备注', blank=True)
    
    class Meta:
        verbose_name = '计算历史'
        verbose_name_plural = '计算历史'
        ordering = ['-created_at']
    
    def __str__(self):
        name = self.project_name or f"计算记录 #{self.id}"
        return f"{name} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    def save(self, *args, **kwargs):
        # 自动计算体积
        self.volume_cm3 = self.length * self.width * self.height
        self.volume_ml = self.volume_cm3
        
        # 如果有树脂类型，计算重量和成本
        if self.resin_type:
            self.weight_grams = self.volume_cm3 * self.resin_type.density
            if self.resin_type.cost_per_gram:
                self.estimated_cost = self.weight_grams * self.resin_type.cost_per_gram
        
        super().save(*args, **kwargs)
