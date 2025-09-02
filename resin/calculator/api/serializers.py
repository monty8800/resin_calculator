"""
Calculator API序列化器
用于API数据的序列化和反序列化，支持树脂计算器的核心功能
"""

from rest_framework import serializers
from ..models import ResinType, CalculationHistory, ProjectTemplate, UserFeedback


class ResinTypeSerializer(serializers.ModelSerializer):
    """树脂类型序列化器"""
    
    class Meta:
        model = ResinType
        fields = [
            'id', 'name', 'description', 'density', 'cost_per_ounce',
            'is_system', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'is_system']


class ProjectTemplateSerializer(serializers.ModelSerializer):
    """项目模板序列化器"""
    
    class Meta:
        model = ProjectTemplate
        fields = [
            'id', 'name', 'description', 'template_type', 'length', 'width', 'height',
            'unit_system', 'is_system', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'is_system']


class CalculationHistorySerializer(serializers.ModelSerializer):
    """计算历史序列化器"""
    resin_type_name = serializers.CharField(source='resin_type.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    
    class Meta:
        model = CalculationHistory
        fields = [
            'id', 'project_name', 'template', 'template_name', 'length', 'width', 'height',
            'unit_system', 'volume_cm3', 'volume_ml', 'resin_type', 'resin_type_name',
            'weight_grams', 'estimated_cost', 'notes', 'created_at'
        ]
        read_only_fields = [
            'id', 'volume_cm3', 'volume_ml', 'weight_grams', 'estimated_cost',
            'created_at', 'resin_type_name', 'template_name'
        ]


class CalculationRequestSerializer(serializers.Serializer):
    """计算请求序列化器"""
    project_name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    template = serializers.IntegerField(required=False, allow_null=True)
    length = serializers.DecimalField(max_digits=10, decimal_places=3)
    width = serializers.DecimalField(max_digits=10, decimal_places=3)
    height = serializers.DecimalField(max_digits=10, decimal_places=3)
    unit_system = serializers.ChoiceField(choices=[('metric', 'Metric'), ('imperial', 'Imperial')])
    resin_type = serializers.IntegerField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True)


class CalculationResultSerializer(serializers.Serializer):
    """计算结果序列化器"""
    volume_cm3 = serializers.DecimalField(max_digits=15, decimal_places=6, read_only=True)
    volume_ml = serializers.DecimalField(max_digits=15, decimal_places=6, read_only=True)
    volume_in3 = serializers.DecimalField(max_digits=15, decimal_places=6, read_only=True, required=False)
    volume_fl_oz = serializers.DecimalField(max_digits=15, decimal_places=6, read_only=True, required=False)
    weight_grams = serializers.DecimalField(max_digits=15, decimal_places=6, read_only=True, required=False)
    estimated_cost = serializers.DecimalField(max_digits=10, decimal_places=4, read_only=True, required=False)
    unit_system = serializers.CharField(read_only=True)
    resin_type_name = serializers.CharField(read_only=True, required=False)
    calculation_id = serializers.IntegerField(read_only=True)


class UserFeedbackSerializer(serializers.ModelSerializer):
    """用户反馈序列化器"""
    
    class Meta:
        model = UserFeedback
        fields = [
            'id', 'feedback_type', 'subject', 'description', 'email',
            'status', 'priority', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'status', 'priority', 'created_at', 'updated_at']
