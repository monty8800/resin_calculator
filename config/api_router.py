from django.conf import settings
from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter

from resin.users.api.views import UserViewSet
from resin.calculator.views import get_template_data

router = DefaultRouter() if settings.DEBUG else SimpleRouter()

router.register("users", UserViewSet)


app_name = "api"
urlpatterns = [
    # Calculator API endpoints
    path("template/<int:template_id>/", get_template_data, name="template_data"),
] + router.urls
