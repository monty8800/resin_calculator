from django.urls import path
from . import views

app_name = 'calculator'

urlpatterns = [
    # 主要功能页面
    path('', views.calculator_home, name='home'),
    path('history/', views.calculation_history, name='history'),
    path('my-history/', views.my_calculation_history, name='my_history'),
    path('calculation/<int:calculation_id>/', views.calculation_detail, name='detail'),
    path('templates/', views.project_templates, name='templates'),
    
    # AJAX接口
    path('api/template/<int:template_id>/', views.get_template_data, name='template_data'),
    
    # 树脂类型管理（需要登录）
    path('resin-types/', views.manage_resin_types, name='manage_resin_types'),
    path('resin-types/add/', views.add_resin_type, name='add_resin_type'),
    path('resin-types/<int:resin_type_id>/edit/', views.edit_resin_type, name='edit_resin_type'),
    path('resin-types/<int:resin_type_id>/delete/', views.delete_resin_type, name='delete_resin_type'),
    
    # 项目模板管理（需要登录）
    path('project-templates/', views.manage_project_templates, name='manage_project_templates'),
    path('project-templates/add/', views.add_project_template, name='add_project_template'),
    path('project-templates/<int:template_id>/edit/', views.edit_project_template, name='edit_project_template'),
    path('templates/delete/<int:template_id>/', views.delete_project_template, name='delete_project_template'),
    
    # 超级管理员功能路由
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/templates/', views.admin_all_templates, name='admin_all_templates'),
    path('admin/resins/', views.admin_all_resins, name='admin_all_resins'),
    path('admin/calculations/', views.admin_all_calculations, name='admin_all_calculations'),
    
    # 删除计算记录
    path('calculation/<int:calculation_id>/delete/', views.delete_calculation, name='delete_calculation'),
]
