"""
Django 管理后台配置

注册并配置 `ResinType`、`ProjectTemplate`、`CalculationHistory` 三个模型在后台的展示，
包括列表字段、筛选项、搜索项、只读字段，以及优化查询（select_related）。
不包含任何业务逻辑变更。
"""

from django.contrib import admin
from .models import ResinType, ProjectTemplate, CalculationHistory


@admin.register(ResinType)
class ResinTypeAdmin(admin.ModelAdmin):
    """树脂类型后台配置

    - list_display: 列表页显示字段
    - list_filter: 侧边筛选项
    - search_fields: 搜索字段（支持模糊匹配）
    - ordering: 默认排序
    """
    list_display = ['name', 'density', 'cost_per_ounce', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(ProjectTemplate)
class ProjectTemplateAdmin(admin.ModelAdmin):
    """项目模板后台配置"""
    list_display = ['name', 'template_type', 'length', 'width', 'height', 'volume_cm3', 'is_active']
    list_filter = ['template_type', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['template_type', 'name']
    
    def volume_cm3(self, obj):
        return f"{obj.volume_cm3:.3f} cm³"
    volume_cm3.short_description = '体积'


@admin.register(CalculationHistory)
class CalculationHistoryAdmin(admin.ModelAdmin):
    """计算历史后台配置"""
    list_display = ['project_name', 'user', 'volume_cm3', 'weight_grams', 'resin_type', 'created_at']
    list_filter = ['unit_system', 'resin_type', 'created_at', 'user']
    search_fields = ['project_name', 'notes', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['volume_cm3', 'volume_ml', 'weight_grams', 'estimated_cost']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'resin_type', 'template')
