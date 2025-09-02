from django.conf import settings
from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework.routers import SimpleRouter

from resin.users.api.views import UserViewSet
from resin.calculator.views import get_template_data
from resin.calculator.api.views import (
    ResinTypeViewSet, ProjectTemplateViewSet, 
    CalculationHistoryViewSet, UserFeedbackViewSet
)

router = DefaultRouter() if settings.DEBUG else SimpleRouter()

# User management
router.register("users", UserViewSet)

# Calculator API endpoints
router.register("resin-types", ResinTypeViewSet)
router.register("templates", ProjectTemplateViewSet)
router.register("calculations", CalculationHistoryViewSet, basename="calculations")
router.register("feedback", UserFeedbackViewSet, basename="feedback")

app_name = "api"
urlpatterns = [
    # Legacy calculator endpoints
    path("template/<int:template_id>/", get_template_data, name="template_data"),
] + router.urls
