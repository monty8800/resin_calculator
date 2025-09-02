"""
Calculator API视图集
提供树脂计算器的RESTful API接口，支持计算、历史记录、模板和树脂类型管理
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from drf_spectacular.utils import extend_schema, extend_schema_view
from django.shortcuts import get_object_or_404

from ..models import ResinType, CalculationHistory, ProjectTemplate, UserFeedback
from .serializers import (
    ResinTypeSerializer, CalculationHistorySerializer, ProjectTemplateSerializer,
    UserFeedbackSerializer, CalculationRequestSerializer, CalculationResultSerializer
)


@extend_schema_view(
    list=extend_schema(
        summary="获取树脂类型列表",
        description="获取所有可用的树脂类型，支持搜索和过滤"
    ),
    retrieve=extend_schema(
        summary="获取树脂类型详情",
        description="根据ID获取特定树脂类型的详细信息"
    ),
    create=extend_schema(
        summary="创建树脂类型",
        description="创建新的树脂类型（需要登录）"
    ),
    update=extend_schema(
        summary="更新树脂类型",
        description="更新现有树脂类型（需要权限）"
    ),
    destroy=extend_schema(
        summary="删除树脂类型",
        description="删除树脂类型（需要权限）"
    )
)
class ResinTypeViewSet(viewsets.ModelViewSet):
    """树脂类型API视图集"""
    queryset = ResinType.objects.all()
    serializer_class = ResinTypeSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_system']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_permissions(self):
        """根据操作类型设置权限"""
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """创建时设置创建者"""
        serializer.save(created_by=self.request.user)


@extend_schema_view(
    list=extend_schema(
        summary="获取项目模板列表",
        description="获取所有可用的项目模板，支持按类型和系统模板过滤"
    ),
    retrieve=extend_schema(
        summary="获取项目模板详情",
        description="根据ID获取特定项目模板的详细信息"
    ),
    create=extend_schema(
        summary="创建项目模板",
        description="创建新的项目模板（需要登录）"
    )
)
class ProjectTemplateViewSet(viewsets.ModelViewSet):
    """项目模板API视图集"""
    queryset = ProjectTemplate.objects.filter(is_active=True)
    serializer_class = ProjectTemplateSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['template_type', 'is_system', 'unit_system']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['template_type', 'name']

    def get_permissions(self):
        """根据操作类型设置权限"""
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """创建时设置创建者和系统标记"""
        is_system = self.request.user.is_staff or self.request.user.is_superuser
        serializer.save(created_by=self.request.user, is_system=is_system)


@extend_schema_view(
    list=extend_schema(
        summary="获取计算历史列表",
        description="获取计算历史记录，登录用户只能看到自己的记录"
    ),
    retrieve=extend_schema(
        summary="获取计算历史详情",
        description="根据ID获取特定计算记录的详细信息"
    ),
    create=extend_schema(
        summary="执行树脂计算",
        description="提交计算参数并保存计算结果到历史记录"
    )
)
class CalculationHistoryViewSet(viewsets.ModelViewSet):
    """计算历史API视图集"""
    serializer_class = CalculationHistorySerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['unit_system', 'resin_type']
    search_fields = ['project_name', 'notes']
    ordering_fields = ['created_at', 'project_name']
    ordering = ['-created_at']

    def get_queryset(self):
        """根据用户权限返回相应的查询集"""
        # 处理schema生成时的情况
        if getattr(self, 'swagger_fake_view', False):
            return CalculationHistory.objects.none()
            
        if self.request.user.is_authenticated:
            if self.request.user.is_staff:
                # 管理员可以看到所有记录
                return CalculationHistory.objects.all()
            else:
                # 普通用户只能看到自己的记录
                return CalculationHistory.objects.filter(user=self.request.user)
        else:
            # 游客用户根据会话查看记录
            session_key = self.request.session.session_key
            if session_key:
                return CalculationHistory.objects.filter(session_key=session_key)
            return CalculationHistory.objects.none()

    def get_permissions(self):
        """设置权限：查看需要认证，创建允许游客"""
        if self.action == 'create':
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """创建时设置用户或会话信息"""
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            # 游客用户使用会话标识
            if not self.request.session.session_key:
                self.request.session.create()
            serializer.save(session_key=self.request.session.session_key)

    @extend_schema(
        request=CalculationRequestSerializer,
        responses=CalculationResultSerializer,
        summary="执行树脂体积计算",
        description="根据提供的尺寸参数计算树脂体积、重量和成本"
    )
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def calculate(self, request):
        """执行计算并返回结果"""
        serializer = CalculationRequestSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            # 创建计算历史记录
            history = CalculationHistory(
                project_name=data.get('project_name', ''),
                length=data['length'],
                width=data['width'],
                height=data['height'],
                unit_system=data['unit_system'],
                notes=data.get('notes', ''),
            )
            
            # 设置模板和树脂类型
            if data.get('template'):
                try:
                    template = ProjectTemplate.objects.get(id=data['template'], is_active=True)
                    history.template = template
                except ProjectTemplate.DoesNotExist:
                    pass
            
            if data.get('resin_type'):
                try:
                    resin_type = ResinType.objects.get(id=data['resin_type'])
                    history.resin_type = resin_type
                except ResinType.DoesNotExist:
                    pass
            
            # 设置用户或会话信息
            if request.user.is_authenticated:
                history.user = request.user
            else:
                if not request.session.session_key:
                    request.session.create()
                history.session_key = request.session.session_key
            
            history.save()
            
            # 准备返回结果
            result = {
                'volume_cm3': float(history.volume_cm3),
                'volume_ml': float(history.volume_ml),
                'weight_grams': float(history.weight_grams) if history.weight_grams else None,
                'estimated_cost': float(history.estimated_cost) if history.estimated_cost else None,
                'unit_system': history.unit_system,
                'resin_type_name': history.resin_type.name if history.resin_type else None,
                'calculation_id': history.id,
            }
            
            # 如果是英制单位，添加英制单位显示
            if data['unit_system'] == 'imperial':
                result['volume_in3'] = float(history.volume_cm3) / 16.387064
                result['volume_fl_oz'] = float(history.volume_ml) / 29.5735
            
            return Response(result, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema_view(
    list=extend_schema(
        summary="获取用户反馈列表",
        description="获取用户反馈列表（管理员可见所有，用户只能看到自己的）"
    ),
    create=extend_schema(
        summary="提交用户反馈",
        description="提交新的用户反馈"
    )
)
class UserFeedbackViewSet(viewsets.ModelViewSet):
    """用户反馈API视图集"""
    serializer_class = UserFeedbackSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['feedback_type', 'status', 'priority']
    search_fields = ['subject', 'description']
    ordering_fields = ['created_at', 'priority']
    ordering = ['-created_at']

    def get_queryset(self):
        """根据用户权限返回相应的查询集"""
        # 处理schema生成时的情况
        if getattr(self, 'swagger_fake_view', False):
            return UserFeedback.objects.none()
            
        if self.request.user.is_staff:
            return UserFeedback.objects.all()
        elif self.request.user.is_authenticated:
            return UserFeedback.objects.filter(user=self.request.user)
        return UserFeedback.objects.none()

    def get_permissions(self):
        """设置权限"""
        if self.action == 'create':
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """创建时设置用户信息"""
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save()
