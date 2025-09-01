from django.contrib import admin
from .models import ResinType, ProjectTemplate, CalculationHistory


@admin.register(ResinType)
class ResinTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'density', 'cost_per_gram', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(ProjectTemplate)
class ProjectTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'length', 'width', 'height', 'volume_cm3', 'is_active']
    list_filter = ['template_type', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['template_type', 'name']
    
    def volume_cm3(self, obj):
        return f"{obj.volume_cm3:.3f} cm³"
    volume_cm3.short_description = '体积'


@admin.register(CalculationHistory)
class CalculationHistoryAdmin(admin.ModelAdmin):
    list_display = ['project_name', 'user', 'volume_cm3', 'weight_grams', 'resin_type', 'created_at']
    list_filter = ['unit_system', 'resin_type', 'created_at', 'user']
    search_fields = ['project_name', 'notes', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['volume_cm3', 'volume_ml', 'weight_grams', 'estimated_cost']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'resin_type', 'template')
