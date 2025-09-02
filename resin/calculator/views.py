"""
视图函数定义

包含用户端与管理员端页面的视图函数：
- 计算器主页、历史记录、详情、删除
- 模板与树脂类型的管理（用户侧）
- 超级管理员的仪表板与全局数据管理

说明：
- 视图仅组织与调度表单/模型，不引入新的业务规则；
- 关键权限由装饰器控制（login_required、staff_member_required）。
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
import json
from .models import ResinType, CalculationHistory, ProjectTemplate, UserFeedback
from .forms import CalculatorForm, ProjectTemplateForm, ResinTypeForm, UserFeedbackForm
from django.contrib.auth import get_user_model
import requests

User = get_user_model()

def get_client_ip(request):
    """
    获取客户端真实IP地址
    考虑代理服务器和负载均衡器的情况
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_location_from_ip(ip_address):
    """
    根据IP地址获取地理位置信息
    使用免费的IP地理位置API服务
    """
    if not ip_address or ip_address in ['127.0.0.1', 'localhost']:
        return "本地开发环境"
    
    try:
        # 使用免费的ipapi.co服务获取地理位置
        response = requests.get(f'https://ipapi.co/{ip_address}/json/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            city = data.get('city', '')
            region = data.get('region', '')
            country = data.get('country_name', '')
            
            # 组合地理位置信息
            location_parts = [part for part in [city, region, country] if part]
            return ', '.join(location_parts) if location_parts else "未知位置"
    except Exception:
        pass
    
    return "位置解析失败"


def calculator_home(request):
    """树脂计算器主页"""
    form = CalculatorForm()
    templates = ProjectTemplate.objects.filter(is_active=True)
    resin_types = ResinType.objects.all()
    
    # 为游客用户确保会话存在，便于历史关联与查询
    if not request.user.is_authenticated and not request.session.session_key:
        request.session.create()
    
    calculation_result = None
    
    # 处理模板参数
    template_id = request.GET.get('template')
    if template_id:
        try:
            selected_template = ProjectTemplate.objects.get(id=template_id, is_active=True)
            # 预填充表单数据
            initial_data = {
                'template': selected_template,
                'length': selected_template.length,
                'width': selected_template.width,
                'height': selected_template.height,
            }
            form = CalculatorForm(initial=initial_data)
        except ProjectTemplate.DoesNotExist:
            messages.warning(request, 'Template not found or inactive.')
    
    if request.method == 'POST':
        form = CalculatorForm(request.POST)
        if form.is_valid():
            # 获取表单数据
            cleaned_data = form.cleaned_data
            
            # 创建计算历史记录
            history = CalculationHistory(
                project_name=cleaned_data.get('project_name', ''),
                template=cleaned_data.get('template'),
                length=cleaned_data['length'],
                width=cleaned_data['width'],
                height=cleaned_data['height'],
                unit_system=cleaned_data['unit_system'],
                resin_type=cleaned_data.get('resin_type'),
                notes=cleaned_data.get('notes', ''),
            )
            
            # 为游客用户保存会话标识
            if request.user.is_authenticated:
                history.user = request.user
            else:
                # 游客模式：使用 session_key 关联历史记录
                if not request.session.session_key:
                    request.session.create()
                history.session_key = request.session.session_key
            
            history.save()
            
            # 准备计算结果
            calculation_result = {
                'volume_cm3': float(history.volume_cm3),
                'volume_ml': float(history.volume_ml),
                'weight_grams': float(history.weight_grams) if history.weight_grams else None,
                'estimated_cost': float(history.estimated_cost) if history.estimated_cost else None,
                'unit_system': history.unit_system,
                'resin_type': history.resin_type.name if history.resin_type else None,
            }
            
            # 转换显示单位
            if cleaned_data['unit_system'] == 'imperial':
                # 转换为英制单位显示
                calculation_result['volume_in3'] = float(history.volume_cm3) / 16.387064  # 1立方英寸 = 16.387064立方厘米
                calculation_result['volume_fl_oz'] = float(history.volume_ml) / 29.5735  # 1液体盎司 = 29.5735毫升
            
            # 处理AJAX请求
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                # 准备显示格式的数据
                display_result = {
                    'volume_display': f"{calculation_result['volume_ml']:.2f} ml ({calculation_result['volume_cm3']:.2f} cm³)",
                    'weight_display': f"{calculation_result['weight_grams']:.2f} g" if calculation_result['weight_grams'] else "N/A",
                    'cost_display': f"${calculation_result['estimated_cost']:.2f}" if calculation_result['estimated_cost'] else "N/A",
                }
                
                # 如果是英制单位，添加英制显示
                if cleaned_data['unit_system'] == 'imperial':
                    display_result['volume_display'] = f"{calculation_result['volume_fl_oz']:.2f} fl oz ({calculation_result['volume_in3']:.3f} in³)"
                
                return JsonResponse({
                    'success': True,
                    'calculation_result': display_result,
                    'should_refresh_recent': True,  # 需要刷新最近计算记录
                })
            
            messages.success(request, 'Calculation completed! Results saved to history.')
        else:
            # 处理AJAX请求的表单验证错误
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                errors = []
                for field, field_errors in form.errors.items():
                    for error in field_errors:
                        errors.append(f"{form.fields[field].label}: {error}")
                
                return JsonResponse({
                    'success': False,
                    'error': 'Form validation failed: ' + '; '.join(errors) if errors else 'Please check input data',
                })
    
    # 获取最近的计算记录（优先用户/会话，若无则回退到全局）
    recent_calculations = CalculationHistory.objects.none()
    if request.user.is_authenticated:
        recent_calculations = CalculationHistory.objects.filter(user=request.user).order_by('-created_at')[:6]
    else:
        session_key = request.session.session_key
        if session_key:
            recent_calculations = CalculationHistory.objects.filter(session_key=session_key).order_by('-created_at')[:6]
    # 回退：若当前用户/会话没有记录，则展示全局最近记录
    if not recent_calculations.exists():
        recent_calculations = CalculationHistory.objects.all().order_by('-created_at')[:6]
    
    context = {
        'form': form,
        'templates': templates,
        'resin_types': resin_types,
        'calculation_result': calculation_result,
        'recent_calculations': recent_calculations,
    }
    
    return render(request, 'calculator/pages/home.html', context)


def get_template_data(request, template_id):
    """获取模板数据的AJAX视图"""
    try:
        template = get_object_or_404(ProjectTemplate, id=template_id, is_active=True)
        data = {
            'length': float(template.length),
            'width': float(template.width),
            'height': float(template.height),
            'unit_system': template.unit_system,
            'name': template.name,
            'description': template.description,
        }
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def calculation_history(request):
    """全局计算历史记录页面 - 显示所有用户的计算记录"""
    # 显示所有用户的计算记录，按创建时间倒序
    history_list = CalculationHistory.objects.all().order_by('-created_at')
    
    # 分页
    paginator = Paginator(history_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_calculations': history_list.count(),
        'is_global_history': True,
    }
    
    return render(request, 'calculator/history.html', context)


@login_required
def my_calculation_history(request):
    """个人计算历史记录页面 - 显示当前用户的计算记录"""
    if request.user.is_authenticated:
        # 已登录用户显示其历史记录
        history_list = CalculationHistory.objects.filter(user=request.user).order_by('-created_at')
    else:
        # 游客用户显示当前会话的历史记录
        session_key = request.session.session_key
        if session_key:
            history_list = CalculationHistory.objects.filter(session_key=session_key).order_by('-created_at')
        else:
            history_list = CalculationHistory.objects.none()
    
    # 分页
    paginator = Paginator(history_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_calculations': history_list.count(),
        'is_global_history': False,
    }
    
    return render(request, 'calculator/history.html', context)


def calculation_detail(request, calculation_id):
    """计算详情页面"""
    # 获取计算记录，不限制用户权限（允许查看所有公开的计算记录）
    calculation = get_object_or_404(CalculationHistory, id=calculation_id)
    
    # 检查是否可以删除（只有记录创建者或管理员可以删除）
    can_delete = False
    if request.user.is_authenticated:
        if calculation.user == request.user or request.user.is_staff:
            can_delete = True
    else:
        # 游客用户只能删除自己会话的记录
        session_key = request.session.session_key
        if session_key and calculation.session_key == session_key:
            can_delete = True
    
    context = {
        'calculation': calculation,
        'can_delete': can_delete,
    }
    
    return render(request, 'calculator/detail.html', context)


@login_required
def manage_resin_types(request):
    """管理树脂类型页面（仅登录用户）"""
    resin_types = ResinType.objects.all()
    
    context = {
        'resin_types': resin_types,
    }
    
    return render(request, 'calculator/user_management/manage_resin_types.html', context)


@login_required
def add_resin_type(request):
    """添加树脂类型"""
    if request.method == 'POST':
        form = ResinTypeForm(request.POST)
        if form.is_valid():
            resin_type = form.save(commit=False)
            resin_type.created_by = request.user
            resin_type.save()
            messages.success(request, 'Resin type added successfully!')
            return redirect('calculator:manage_resin_types')
    else:
        form = ResinTypeForm()
    
    context = {
        'form': form,
        'title': '添加树脂类型',
    }
    
    return render(request, 'calculator/user_management/resin_type_form.html', context)


@login_required
def edit_resin_type(request, resin_type_id):
    """编辑树脂类型"""
    resin_type = get_object_or_404(ResinType, id=resin_type_id)
    
    # 检查权限：只有创建者或管理员可以编辑，系统类型不能编辑
    if resin_type.is_system or (resin_type.created_by and resin_type.created_by != request.user and not request.user.is_staff):
        messages.error(request, 'You do not have permission to edit this resin type.')
        return redirect('calculator:manage_resin_types')
    
    if request.method == 'POST':
        form = ResinTypeForm(request.POST, instance=resin_type)
        if form.is_valid():
            form.save()
            messages.success(request, 'Resin type updated successfully!')
            return redirect('calculator:manage_resin_types')
    else:
        form = ResinTypeForm(instance=resin_type)
    
    context = {
        'form': form,
        'title': f'Edit Resin Type - {resin_type.name}',
        'resin_type': resin_type,
    }
    
    return render(request, 'calculator/user_management/resin_type_form.html', context)


@login_required
@require_http_methods(["POST"])
def delete_resin_type(request, resin_type_id):
    """删除树脂类型"""
    resin_type = get_object_or_404(ResinType, id=resin_type_id)
    
    # 检查权限：只有创建者或管理员可以删除，系统类型不能删除
    if resin_type.is_system or (resin_type.created_by and resin_type.created_by != request.user and not request.user.is_staff):
        messages.error(request, 'You do not have permission to delete this resin type.')
        return redirect('calculator:manage_resin_types')
    
    resin_type.delete()
    messages.success(request, f'Resin type "{resin_type.name}" has been deleted.')
    return redirect('calculator:manage_resin_types')


def project_templates(request):
    """项目模板页面"""
    search_query = request.GET.get('search', '')
    template_filter = request.GET.get('filter', 'all')  # all, system, user
    
    # 基础查询
    templates = ProjectTemplate.objects.filter(is_active=True)
    
    # 搜索过滤
    if search_query:
        from django.db import models
        templates = templates.filter(
            models.Q(name__icontains=search_query) |
            models.Q(description__icontains=search_query)
        )
    
    # 类型过滤
    if template_filter == 'system':
        templates = templates.filter(is_system=True)
    elif template_filter == 'user':
        templates = templates.filter(is_system=False)
    
    templates = templates.order_by('template_type', 'name')
    
    # 分页
    paginator = Paginator(templates, 12)  # 每页12个模板
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # 按类型分组（仅当前页）
    templates_by_type = {}
    system_templates = {}
    user_templates = {}
    
    for template in page_obj:
        template_type = template.get_template_type_display()
        
        if template.is_system:
            if template_type not in system_templates:
                system_templates[template_type] = []
            system_templates[template_type].append(template)
        else:
            if template_type not in user_templates:
                user_templates[template_type] = []
            user_templates[template_type].append(template)
    
    context = {
        'page_obj': page_obj,
        'system_templates': system_templates,
        'user_templates': user_templates,
        'search_query': search_query,
        'template_filter': template_filter,
        'total_count': paginator.count,
        'system_count': ProjectTemplate.objects.filter(is_active=True, is_system=True).count(),
        'user_count': ProjectTemplate.objects.filter(is_active=True, is_system=False).count(),
    }
    
    return render(request, 'calculator/templates.html', context)


@login_required
def manage_project_templates(request):
    """管理项目模板页面（仅登录用户）"""
    from django.db import models
    templates = ProjectTemplate.objects.filter(
        models.Q(created_by=request.user) | models.Q(is_system=True)
    ).order_by('-created_at')
    
    context = {
        'templates': templates,
    }
    
    return render(request, 'calculator/user_management/manage_project_templates.html', context)


@login_required
def add_project_template(request):
    """添加项目模板"""
    if request.method == 'POST':
        form = ProjectTemplateForm(request.POST)
        if form.is_valid():
            template = form.save(commit=False)
            template.created_by = request.user
            # 管理员或工作人员创建的模板自动标记为系统模板
            template.is_system = request.user.is_staff or request.user.is_superuser
            template.save()
            messages.success(request, 'Template created successfully!')
            return redirect('calculator:manage_project_templates')
    else:
        form = ProjectTemplateForm()
    
    context = {
        'form': form,
        'title': '添加新模板',
    }
    
    return render(request, 'calculator/user_management/project_template_form.html', context)


@login_required
def edit_project_template(request, template_id):
    """编辑项目模板"""
    template = get_object_or_404(ProjectTemplate, id=template_id)
    
    # 检查权限：只有创建者或管理员可以编辑
    if template.created_by != request.user and not request.user.is_staff:
        messages.error(request, 'You do not have permission to edit this template.')
        return redirect('calculator:manage_project_templates')
    
    # 系统模板只有管理员可以编辑
    if template.is_system and not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'System templates can only be edited by administrators.')
        return redirect('calculator:manage_project_templates')
    
    if request.method == 'POST':
        form = ProjectTemplateForm(request.POST, instance=template)
        if form.is_valid():
            updated_template = form.save(commit=False)
            # 保持系统模板标记逻辑
            if request.user.is_staff or request.user.is_superuser:
                updated_template.is_system = True
            updated_template.save()
            messages.success(request, 'Template updated successfully!')
            return redirect('calculator:manage_project_templates')
    else:
        form = ProjectTemplateForm(instance=template)
    
    context = {
        'form': form,
        'template': template,
        'title': 'Edit Template',
    }
    
    return render(request, 'calculator/user_management/project_template_form.html', context)


@login_required
def delete_project_template(request, template_id):
    """删除项目模板"""
    template = get_object_or_404(ProjectTemplate, id=template_id)
    
    # 检查权限：只有创建者或管理员可以删除
    if template.created_by != request.user and not request.user.is_staff:
        messages.error(request, 'You do not have permission to delete this template.')
        return redirect('calculator:manage_project_templates')
    
    # 系统模板只有超级管理员可以删除
    if template.is_system and not request.user.is_superuser:
        messages.error(request, 'System templates can only be deleted by superadministrators.')
        return redirect('calculator:manage_project_templates')
    
    if request.method == 'POST':
        template.delete()
        messages.success(request, 'Template deleted successfully!')
    
    return redirect('calculator:manage_project_templates')


@require_http_methods(["POST"])
def delete_calculation(request, calculation_id):
    """删除计算记录"""
    if request.user.is_authenticated:
        calculation = get_object_or_404(
            CalculationHistory, 
            id=calculation_id, 
            user=request.user
        )
    else:
        session_key = request.session.session_key
        calculation = get_object_or_404(
            CalculationHistory, 
            id=calculation_id, 
            session_key=session_key
        )
    
    calculation.delete()
    messages.success(request, 'Calculation record deleted.')
    return redirect('calculator:history')


# 超级管理员功能视图
@staff_member_required
def admin_dashboard(request):
    """管理员仪表板页面 - 仅超级管理员"""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Superadministrator privileges required.")
        return redirect('calculator:home')
    
    # 统计数据
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    superusers = User.objects.filter(is_superuser=True).count()
    
    total_templates = ProjectTemplate.objects.count()
    system_templates = ProjectTemplate.objects.filter(is_system=True).count()
    user_templates = ProjectTemplate.objects.filter(is_system=False).count()
    active_templates = ProjectTemplate.objects.filter(is_active=True).count()
    
    total_resins = ResinType.objects.count()
    system_resins = ResinType.objects.filter(is_system=True).count()
    
    total_calculations = CalculationHistory.objects.count()
    user_calculations = CalculationHistory.objects.filter(user__isnull=False).count()
    guest_calculations = CalculationHistory.objects.filter(user__isnull=True).count()
    
    # Feedback统计
    total_feedback = UserFeedback.objects.count()
    new_feedback = UserFeedback.objects.filter(status='new').count()
    urgent_feedback = UserFeedback.objects.filter(priority='urgent').count()
    feedback_by_type = {
        'bug': UserFeedback.objects.filter(feedback_type='bug').count(),
        'feature': UserFeedback.objects.filter(feedback_type='feature').count(),
        'improvement': UserFeedback.objects.filter(feedback_type='improvement').count(),
        'general': UserFeedback.objects.filter(feedback_type='general').count(),
    }
    
    # 最近活动
    recent_users = User.objects.filter(is_active=True).order_by('-date_joined')[:5]
    recent_calculations = CalculationHistory.objects.select_related('user', 'resin_type').order_by('-created_at')[:10]
    recent_templates = ProjectTemplate.objects.filter(is_system=False).select_related('created_by').order_by('-created_at')[:5]
    recent_feedback = UserFeedback.objects.select_related('user').order_by('-created_at')[:5]
    
    # 本月统计
    from django.utils import timezone
    from datetime import datetime, timedelta
    
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    monthly_calculations = CalculationHistory.objects.filter(created_at__gte=month_start).count()
    monthly_users = User.objects.filter(date_joined__gte=month_start).count()
    monthly_templates = ProjectTemplate.objects.filter(created_at__gte=month_start, is_system=False).count()
    monthly_feedback = UserFeedback.objects.filter(created_at__gte=month_start).count()
    
    context = {
        # 总体统计
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
        'superusers': superusers,
        'total_templates': total_templates,
        'system_templates': system_templates,
        'user_templates': user_templates,
        'active_templates': active_templates,
        'total_resins': total_resins,
        'system_resins': system_resins,
        'total_calculations': total_calculations,
        'user_calculations': user_calculations,
        'guest_calculations': guest_calculations,
        
        # Feedback统计
        'total_feedback': total_feedback,
        'new_feedback': new_feedback,
        'urgent_feedback': urgent_feedback,
        'feedback_by_type': feedback_by_type,
        
        # 本月统计
        'monthly_calculations': monthly_calculations,
        'monthly_users': monthly_users,
        'monthly_templates': monthly_templates,
        'monthly_feedback': monthly_feedback,
        
        # 最近活动
        'recent_users': recent_users,
        'recent_calculations': recent_calculations,
        'recent_templates': recent_templates,
        'recent_feedback': recent_feedback,
    }
    return render(request, 'calculator/admin/admin_dashboard.html', context)


@staff_member_required
def admin_users(request):
    """用户管理页面 - 仅超级管理员"""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Superadministrator privileges required.")
        return redirect('calculator:home')
    
    search_query = request.GET.get('search', '')
    users = User.objects.all()
    
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(name__icontains=search_query)
        )
    
    # 分页
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_users': users.count(),
    }
    return render(request, 'calculator/admin/admin_users.html', context)


@staff_member_required
def admin_all_templates(request):
    """所有模板管理页面 - 仅超级管理员"""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Superadministrator privileges required.")
        return redirect('calculator:home')
    
    search_query = request.GET.get('search', '')
    template_filter = request.GET.get('filter', 'all')
    
    templates = ProjectTemplate.objects.all()
    
    if search_query:
        templates = templates.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    if template_filter == 'system':
        templates = templates.filter(is_system=True)
    elif template_filter == 'user':
        templates = templates.filter(is_system=False)
    
    # 分页
    paginator = Paginator(templates, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'template_filter': template_filter,
        'total_templates': templates.count(),
    }
    return render(request, 'calculator/admin/admin_templates.html', context)


@staff_member_required
def admin_all_resins(request):
    """所有胶水管理页面 - 仅超级管理员"""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Superadministrator privileges required.")
        return redirect('calculator:home')
    
    search_query = request.GET.get('search', '')
    resins = ResinType.objects.all()
    
    if search_query:
        resins = resins.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # 分页
    paginator = Paginator(resins, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_resins': resins.count(),
    }
    return render(request, 'calculator/admin/admin_resins.html', context)


@staff_member_required
def admin_all_calculations(request):
    """所有计算历史管理页面 - 仅超级管理员"""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Superadministrator privileges required.")
        return redirect('calculator:home')
    
    search_query = request.GET.get('search', '')
    calculations = CalculationHistory.objects.all().select_related('user', 'resin_type')
    
    if search_query:
        calculations = calculations.filter(
            Q(project_name__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(resin_type__name__icontains=search_query)
        )
    
    # 分页
    paginator = Paginator(calculations, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_calculations': calculations.count(),
    }
    return render(request, 'calculator/admin/admin_calculations.html', context)


def submit_feedback(request):
    """提交用户反馈"""
    if request.method == 'POST':
        form = UserFeedbackForm(request.POST, user=request.user)
        if form.is_valid():
            feedback = form.save()
            
            # 自动收集技术信息
            feedback.browser_info = request.META.get('HTTP_USER_AGENT', '')
            feedback.page_url = request.META.get('HTTP_REFERER', '')
            
            # 收集IP地址和地理位置信息
            client_ip = get_client_ip(request)
            feedback.ip_address = client_ip
            feedback.user_location = get_location_from_ip(client_ip)
            
            feedback.save()
            
            messages.success(request, 'Thank you for your feedback! We will process and respond as soon as possible.')
            return redirect('calculator:home')
    else:
        form = UserFeedbackForm(user=request.user)
    
    context = {
        'form': form,
    }
    return render(request, 'calculator/pages/feedback_form.html', context)


@staff_member_required
def admin_feedback_list(request):
    """管理员查看反馈列表"""
    status_filter = request.GET.get('status', '')
    feedback_type_filter = request.GET.get('type', '')
    search_query = request.GET.get('search', '')
    
    feedbacks = UserFeedback.objects.all()
    
    # 状态筛选
    if status_filter:
        feedbacks = feedbacks.filter(status=status_filter)
    
    # 类型筛选
    if feedback_type_filter:
        feedbacks = feedbacks.filter(feedback_type=feedback_type_filter)
    
    # 搜索
    if search_query:
        feedbacks = feedbacks.filter(
            Q(subject__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # 分页
    paginator = Paginator(feedbacks, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'feedback_type_filter': feedback_type_filter,
        'status_choices': UserFeedback.STATUS_CHOICES,
        'type_choices': UserFeedback.FEEDBACK_TYPE_CHOICES,
        'total_feedbacks': feedbacks.count(),
    }
    return render(request, 'calculator/admin/admin_feedback.html', context)


@staff_member_required
def admin_feedback_detail(request, feedback_id):
    """管理员查看反馈详情并处理"""
    feedback = get_object_or_404(UserFeedback, id=feedback_id)
    
    if request.method == 'POST':
        # 更新反馈状态、优先级和管理员备注
        feedback.status = request.POST.get('status', feedback.status)
        feedback.priority = request.POST.get('priority', feedback.priority)
        feedback.admin_notes = request.POST.get('admin_notes', feedback.admin_notes)
        
        # 如果状态改为已解决，记录解决时间
        if feedback.status == 'resolved' and not feedback.resolved_at:
            feedback.resolved_at = timezone.now()
        
        feedback.save()
        messages.success(request, 'Feedback status updated')
        return redirect('calculator:admin_feedback_detail', feedback_id=feedback.id)
    
    context = {
        'feedback': feedback,
        'status_choices': UserFeedback.STATUS_CHOICES,
        'priority_choices': UserFeedback.PRIORITY_CHOICES,
    }
    return render(request, 'calculator/admin/admin_feedback_detail.html', context)


def privacy_policy(request):
    """隐私政策页面"""
    return render(request, 'calculator/pages/privacy_policy.html')


def terms_of_service(request):
    """服务条款页面"""
    return render(request, 'calculator/pages/terms_of_service.html')


def about_us(request):
    """关于我们页面"""
    return render(request, 'calculator/pages/about_us.html')

def user_guide(request):
    """用户指南页面"""
    return render(request, 'calculator/pages/user_guide.html')


@require_http_methods(["POST"])
def save_calculation_result(request):
    """保存计算结果到历史记录"""
    try:
        data = json.loads(request.body)
        
        # 确保会话存在
        if not request.session.session_key:
            request.session.create()
        
        # 创建计算历史记录
        calculation = CalculationHistory(
            user=request.user if request.user.is_authenticated else None,
            session_key=request.session.session_key if not request.user.is_authenticated else None,
            project_name=data.get('project_name', ''),
            length=data['length'],
            width=data['width'],
            height=data['height'],
            unit_system=data['unit_system'],
            notes=data.get('notes', ''),
        )
        
        # 如果有树脂类型，添加树脂信息
        if data.get('resin_type_id'):
            try:
                resin_type = ResinType.objects.get(id=data['resin_type_id'])
                calculation.resin_type = resin_type
            except ResinType.DoesNotExist:
                pass
        
        calculation.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Calculation results saved to history',
            'calculation_id': calculation.id
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Save failed: {str(e)}'
        }, status=400)
