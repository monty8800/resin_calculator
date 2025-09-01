from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from decimal import Decimal

User = get_user_model()


class ResinType(models.Model):
    """树脂类型模型"""
    name = models.CharField(max_length=100, verbose_name="Resin Name")
    density = models.DecimalField(max_digits=5, decimal_places=3, verbose_name="Density (g/cm³)",
                                validators=[MinValueValidator(Decimal('0.001'))])
    cost_per_gram = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name="Cost per gram ($)")
    description = models.TextField(blank=True, verbose_name="Description")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Created By")
    is_system = models.BooleanField(default=False, verbose_name="System Resin Type")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    
    class Meta:
        verbose_name = "Resin Type"
        verbose_name_plural = "Resin Types"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class ProjectTemplate(models.Model):
    """项目模板模型"""
    TEMPLATE_TYPES = [
        ('bookmark', 'Bookmark'),
        ('jewelry', 'Jewelry'),
        ('coaster', 'Coaster'),
        ('keychain', 'Keychain'),
        ('pendant', 'Pendant'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=100, verbose_name="Template Name")
    template_type = models.CharField(max_length=20, choices=TEMPLATE_TYPES, verbose_name="Template Type")
    length = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Length (cm)",
                               validators=[MinValueValidator(Decimal('0.001'))])
    width = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Width (cm)",
                              validators=[MinValueValidator(Decimal('0.001'))])
    height = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Height (cm)",
                               validators=[MinValueValidator(Decimal('0.001'))])
    description = models.TextField(blank=True, verbose_name="Description")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    created_by = models.ForeignKey('users.User', on_delete=models.CASCADE, null=True, blank=True, verbose_name="Created By")
    is_system = models.BooleanField(default=False, verbose_name="Is System Template")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    
    class Meta:
        verbose_name = "Project Template"
        verbose_name_plural = "Project Templates"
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
        ('metric', 'Metric'),
        ('imperial', 'Imperial'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, 
                           verbose_name="User")
    session_key = models.CharField(max_length=40, null=True, blank=True, verbose_name="Session Key")
    
    # 项目信息
    project_name = models.CharField(max_length=200, blank=True, verbose_name="Project Name")
    template = models.ForeignKey(ProjectTemplate, on_delete=models.SET_NULL, 
                               null=True, blank=True, verbose_name="Template Used")
    
    # 尺寸信息
    length = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Length")
    width = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Width")
    height = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Height")
    density = models.DecimalField(max_digits=5, decimal_places=3, verbose_name="Density (g/cm³)", default=Decimal('1.000'))
    unit_system = models.CharField(max_length=10, choices=UNIT_CHOICES, default='metric', verbose_name="Unit System")
    
    # 树脂信息
    resin_type = models.ForeignKey(ResinType, on_delete=models.SET_NULL, 
                                 null=True, blank=True, verbose_name="Resin Type")
    
    # 计算结果
    volume_cm3 = models.DecimalField(max_digits=12, decimal_places=3, verbose_name="Volume (cm³)")
    volume_ml = models.DecimalField(max_digits=12, decimal_places=3, verbose_name="Volume (ml)")
    weight_grams = models.DecimalField(max_digits=12, decimal_places=3, 
                                     null=True, blank=True, verbose_name="Weight (g)")
    estimated_cost = models.DecimalField(max_digits=12, decimal_places=4, 
                                       null=True, blank=True, verbose_name="Estimated Cost")
    
    # 元数据
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    notes = models.TextField(blank=True, verbose_name="Notes")
    
    class Meta:
        verbose_name = "Calculation History"
        verbose_name_plural = "Calculation History"
        ordering = ['-created_at']
    
    def __str__(self):
        name = self.project_name or f"Calculation #{self.id}"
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
