"""
数据模型定义

包含树脂计算器核心数据模型：
- ResinType: 树脂类型，包含密度与成本等信息
- ProjectTemplate: 项目模板，支持公制/英制尺寸与体积计算
- CalculationHistory: 计算历史，保存一次计算的输入与结果

注意事项：
- 体积/重量/成本的计算在 `CalculationHistory.save()` 中自动完成
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from decimal import Decimal

User = get_user_model()


class ResinType(models.Model):
    """树脂类型模型"""
    name = models.CharField(max_length=100, verbose_name="树脂名称")
    density = models.DecimalField(max_digits=5, decimal_places=3, verbose_name="密度 (g/cm³)",
                                validators=[MinValueValidator(Decimal('0.001'))])
    cost_per_ounce = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True, verbose_name="每盎司成本 ($)")
    description = models.TextField(blank=True, verbose_name="描述")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="创建者")
    is_system = models.BooleanField(default=False, verbose_name="系统树脂类型")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    
    class Meta:
        verbose_name = "树脂类型"
        verbose_name_plural = "树脂类型"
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
    
    UNIT_CHOICES = [
        ('metric', 'cm'),
        ('imperial', 'inches'),
    ]
    
    name = models.CharField(max_length=100, verbose_name="Template Name")
    template_type = models.CharField(max_length=20, choices=TEMPLATE_TYPES, verbose_name="Template Type")
    unit_system = models.CharField(max_length=10, choices=UNIT_CHOICES, default='imperial', verbose_name="Unit System")
    length = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Length",
                               validators=[MinValueValidator(Decimal('0.001'))])
    width = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Width",
                              validators=[MinValueValidator(Decimal('0.001'))])
    height = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="Height",
                               validators=[MinValueValidator(Decimal('0.001'))])
    description = models.TextField(blank=True, verbose_name="Description")
    is_active = models.BooleanField(default=True, verbose_name="Is Active")
    created_by = models.ForeignKey('users.User', on_delete=models.CASCADE, null=True, blank=True, verbose_name="Creator")
    is_system = models.BooleanField(default=False, verbose_name="System Template")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    
    class Meta:
        verbose_name = "项目模板"
        verbose_name_plural = "项目模板"
        ordering = ['template_type', 'name']
    
    def __str__(self):
        return f"{self.get_template_type_display()} - {self.name}"
    
    @property
    def volume_cm3(self):
        """计算体积 (立方厘米)"""
        if self.unit_system == 'imperial':
            # 将英寸转换为厘米 (1英寸 = 2.54厘米)
            length_cm = self.length * Decimal('2.54')
            width_cm = self.width * Decimal('2.54')
            height_cm = self.height * Decimal('2.54')
            return length_cm * width_cm * height_cm
        return self.length * self.width * self.height
    
    @property
    def volume_ml(self):
        """计算体积 (毫升)"""
        return self.volume_cm3
    
    @property
    def volume_in3(self):
        """计算体积 (立方英寸)"""
        if self.unit_system == 'metric':
            # 将厘米转换为英寸 (1厘米 = 0.393701英寸)
            length_in = self.length * Decimal('0.393701')
            width_in = self.width * Decimal('0.393701')
            height_in = self.height * Decimal('0.393701')
            return length_in * width_in * height_in
        return self.length * self.width * self.height
    
    def get_dimensions_display(self):
        """获取尺寸显示文本"""
        if self.unit_system == 'imperial':
            return f"{self.length} × {self.width} × {self.height} in"
        return f"{self.length} × {self.width} × {self.height} cm"


class CalculationHistory(models.Model):
    """计算历史记录模型"""
    UNIT_CHOICES = [
        ('metric', 'Metric'),
        ('imperial', 'Imperial'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, 
                           verbose_name="用户")
    session_key = models.CharField(max_length=40, null=True, blank=True, verbose_name="会话密钥")
    
    # 项目信息
    project_name = models.CharField(max_length=200, blank=True, verbose_name="项目名称")
    template = models.ForeignKey(ProjectTemplate, on_delete=models.SET_NULL, 
                               null=True, blank=True, verbose_name="使用的模板")
    
    # 尺寸信息
    length = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="长度")
    width = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="宽度")
    height = models.DecimalField(max_digits=8, decimal_places=3, verbose_name="高度")
    density = models.DecimalField(max_digits=5, decimal_places=3, verbose_name="密度 (g/cm³)", default=Decimal('1.000'))
    unit_system = models.CharField(max_length=10, choices=UNIT_CHOICES, default='metric', verbose_name="单位系统")
    
    # 树脂信息
    resin_type = models.ForeignKey(ResinType, on_delete=models.SET_NULL, 
                                 null=True, blank=True, verbose_name="树脂类型")
    
    # 计算结果
    volume_cm3 = models.DecimalField(max_digits=12, decimal_places=3, verbose_name="体积 (cm³)")
    volume_ml = models.DecimalField(max_digits=12, decimal_places=3, verbose_name="体积 (ml)")
    weight_grams = models.DecimalField(max_digits=12, decimal_places=3, 
                                     null=True, blank=True, verbose_name="重量 (g)")
    estimated_cost = models.DecimalField(max_digits=12, decimal_places=4, 
                                       null=True, blank=True, verbose_name="预估成本")
    
    # 元数据
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    notes = models.TextField(blank=True, verbose_name="备注")
    
    class Meta:
        verbose_name = "计算历史"
        verbose_name_plural = "计算历史"
        ordering = ['-created_at']
    
    def __str__(self):
        name = self.project_name or f"Calculation #{self.id}"
        return f"{name} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    def save(self, *args, **kwargs):
        # 自动计算体积（内部统一以厘米与毫升存储；英制在表单清洗阶段已转换）
        self.volume_cm3 = self.length * self.width * self.height
        self.volume_ml = self.volume_cm3
        
        # 如果有树脂类型，计算重量（g=体积cm3*密度）与成本（$=重量*单价）
        if self.resin_type:
            self.weight_grams = self.volume_cm3 * self.resin_type.density
            if self.resin_type.cost_per_ounce:
                # 将重量从克转换为盎司 (1盎司 = 28.3495克)
                weight_ounces = self.weight_grams / Decimal('28.3495')
                self.estimated_cost = weight_ounces * self.resin_type.cost_per_ounce
        
        super().save(*args, **kwargs)


class UserFeedback(models.Model):
    """用户反馈模型"""
    
    FEEDBACK_TYPE_CHOICES = [
        ('bug', _('Bug Report')),
        ('feature', _('Feature Request')),
        ('improvement', _('Improvement Suggestion')),
        ('general', _('General Feedback')),
    ]
    
    PRIORITY_CHOICES = [
        ('low', _('Low')),
        ('medium', _('Medium')),
        ('high', _('High')),
        ('urgent', _('Urgent')),
    ]
    
    STATUS_CHOICES = [
        ('new', _('New')),
        ('in_progress', _('In Progress')),
        ('resolved', _('Resolved')),
        ('closed', _('Closed')),
    ]
    
    # 基本信息
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, 
                            verbose_name="User", help_text="User who submitted the feedback, can be empty for anonymous users")
    email = models.EmailField(verbose_name="Email", help_text="Email address for feedback response")
    subject = models.CharField(max_length=200, verbose_name="Subject")
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_TYPE_CHOICES, 
                                   default='general', verbose_name="Feedback Type")
    
    # 反馈内容
    description = models.TextField(verbose_name="Description")
    steps_to_reproduce = models.TextField(blank=True, verbose_name="Steps to Reproduce", 
                                        help_text="If this is a bug report, please describe the steps to reproduce")
    expected_behavior = models.TextField(blank=True, verbose_name="Expected Behavior")
    actual_behavior = models.TextField(blank=True, verbose_name="Actual Behavior")
    
    # 技术信息
    browser_info = models.CharField(max_length=200, blank=True, verbose_name="浏览器信息")
    device_info = models.CharField(max_length=200, blank=True, verbose_name="设备信息")
    page_url = models.URLField(blank=True, verbose_name="页面URL")
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name="IP地址")
    user_location = models.CharField(max_length=100, blank=True, verbose_name="用户地理位置", help_text="基于IP地址解析的地理位置信息")
    
    # 管理信息
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, 
                              default='medium', verbose_name="优先级")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, 
                            default='new', verbose_name="处理状态")
    admin_notes = models.TextField(blank=True, verbose_name="管理员备注")
    
    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name="解决时间")
    
    class Meta:
        verbose_name = "用户反馈"
        verbose_name_plural = "用户反馈"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['feedback_type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.subject} - {self.get_feedback_type_display()}"
    
    @property
    def is_anonymous(self):
        """判断是否为匿名反馈"""
        return self.user is None
    
    @property
    def submitter_name(self):
        """获取提交者名称"""
        if self.user:
            return self.user.get_full_name() or self.user.username
        return "Anonymous User"
