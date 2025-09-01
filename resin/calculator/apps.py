"""
calculator 应用配置

本模块用于声明 Django 应用的配置类，设置应用名称、默认主键类型、
以及在 Django 后台中的显示名称等。此处不包含业务逻辑。
"""

from django.apps import AppConfig


class CalculatorConfig(AppConfig):
    """树脂计算器应用配置类

    - default_auto_field: 默认的主键字段类型
    - name: 应用的 Python 路径（必须与 INSTALLED_APPS 对应）
    - verbose_name: 后台显示名称（中文）
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'resin.calculator'
    verbose_name = '树脂计算器'
