from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from decimal import Decimal
import json

from .models import ResinType, ProjectTemplate, CalculationHistory
from .forms import CalculatorForm, ResinTypeForm


def calculator_home(request):
    """树脂计算器主页"""
    form = CalculatorForm()
    templates = ProjectTemplate.objects.filter(is_active=True)
    resin_types = ResinType.objects.all()
    
    calculation_result = None
    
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
            
            messages.success(request, 'Calculation completed! Result saved to history.')
    
    context = {
        'form': form,
        'templates': templates,
        'resin_types': resin_types,
        'calculation_result': calculation_result,
    }
    
    return render(request, 'calculator/home.html', context)


def get_template_data(request, template_id):
    """获取模板数据的AJAX视图"""
    try:
        template = get_object_or_404(ProjectTemplate, id=template_id, is_active=True)
        data = {
            'length': float(template.length),
            'width': float(template.width),
            'height': float(template.height),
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
    
    return render(request, 'calculator/manage_resin_types.html', context)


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
        'title': 'Add Resin Type',
    }
    
    return render(request, 'calculator/resin_type_form.html', context)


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
    
    return render(request, 'calculator/resin_type_form.html', context)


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


def templates_list(request):
    """项目模板列表页面"""
    templates = ProjectTemplate.objects.filter(is_active=True)
    
    # 按类型分组
    templates_by_type = {}
    for template in templates:
        template_type = template.get_template_type_display()
        if template_type not in templates_by_type:
            templates_by_type[template_type] = []
        templates_by_type[template_type].append(template)
    
    context = {
        'templates_by_type': templates_by_type,
    }
    
    return render(request, 'calculator/templates.html', context)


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
    messages.success(request, '计算记录已删除。')
    return redirect('calculator:history')
