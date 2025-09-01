from allauth.account.forms import SignupForm
from allauth.socialaccount.forms import SignupForm as SocialSignupForm
from django.contrib.auth import forms as admin_forms
from django.utils.translation import gettext_lazy as _

from .models import User


class UserAdminChangeForm(admin_forms.UserChangeForm):
    class Meta(admin_forms.UserChangeForm.Meta):  # type: ignore[name-defined]
        model = User


class UserAdminCreationForm(admin_forms.AdminUserCreationForm):
    """
    管理后台用户创建表单。
    要修改用户注册，请查看UserSignupForm和UserSocialSignupForm。
    """

    class Meta(admin_forms.UserCreationForm.Meta):  # type: ignore[name-defined]
        model = User
        error_messages = {
            "username": {"unique": _("此用户名已被使用。")},
        }


class UserSignupForm(SignupForm):
    """
    在用户注册页面/屏幕上渲染的表单。
    默认字段将自动添加。
    社交账户创建的账户请查看UserSocialSignupForm。
    """


class UserSocialSignupForm(SocialSignupForm):
    """
    当用户使用社交账户注册时渲染的表单。
    默认字段将自动添加。
    其他情况请查看UserSignupForm。
    """
