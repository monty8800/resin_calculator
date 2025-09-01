from django.contrib.auth.models import AbstractUser
from django.db.models import CharField
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    树脂计算器的默认自定义用户模型。
    如果添加需要在用户注册时填写的字段，
    请相应检查forms.SignupForm和forms.SocialSignupForms。
    """

    # 名字和姓氏字段不能涵盖全球的姓名模式
    name = CharField(_("用户姓名"), blank=True, max_length=255)
    first_name = None  # type: ignore[assignment]
    last_name = None  # type: ignore[assignment]

    def get_absolute_url(self) -> str:
        """获取用户详情页面的URL。

        Returns:
            str: 用户详情页面的URL。

        """
        return reverse("users:detail", kwargs={"username": self.username})
