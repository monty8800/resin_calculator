"""
自定义模板过滤器：数学运算相关

当前提供：
- div: 安全除法，将两个值转换为 float 后相除；若出现非法输入、除零或类型错误则返回 0。

用法示例（Django 模板）：
    {{ value|div:arg }}
"""

from django import template

register = template.Library()

@register.filter
def div(value, arg):
    """安全除法过滤器：返回 value / arg 的结果（float）。

    参数：
    - value: 被除数，可转换为 float 的值
    - arg: 除数，可转换为 float 的值

    返回：
    - 计算成功时返回 float 结果；
    - 遇到 ValueError / ZeroDivisionError / TypeError 时返回 0。
    """
    try:
        return float(value) / float(arg)
    except (ValueError, ZeroDivisionError, TypeError):
        return 0
