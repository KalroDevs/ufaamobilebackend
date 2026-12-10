# ufaamobilebackend/urls.py
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView, TemplateView
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework_simplejwt.views import TokenRefreshView
from django.http import JsonResponse

# Import the API view that handles the token validation
from apps.api.views import verify_email

admin.site.site_header = "UFAA Reunify Mobile Admin"
admin.site.site_title = "UFAA Reunify Mobile Admin"
admin.site.index_title = "Welcome to the UFAA Mobile Dashboard"


schema_view = get_schema_view(
    openapi.Info(
        title="Unclaimed Financial Assets Authority - Online Claims API",
        default_version='v1',
        description="API for UFAA Kenya Mobile App with SOAP Integration",
        terms_of_service="https://ufaa.go.ke/terms-of-use",
        contact=openapi.Contact(email="info@ufaa.go.ke"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
)

def handler404(request, exception):
    """Custom 404 handler that returns JSON"""
    return JsonResponse({
        'success': False,
        'error': 'Endpoint not found',
        'detail': f'The requested endpoint "{request.path}" does not exist',
        'status_code': 404
    }, status=404)

def handler500(request):
    """Custom 500 handler that returns JSON"""
    return JsonResponse({
        'success': False,
        'error': 'Internal server error',
        'detail': 'An unexpected error occurred',
        'status_code': 500
    }, status=500)


urlpatterns = [
   # path('oidc/', include('oauth2_authcodeflow.urls')),
    path('oidc/', include('apps.oidc.urls')),
    path('', include('guest_portal.urls')),
    path('admin/logout/', auth_views.LogoutView.as_view(), name='admin_logout'),
    path('admin/', admin.site.urls),
    path('api/live/', include('apps.live_operations.urls')),

    # REST API endpoints
    path('api/', include('apps.api.urls')),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/iprs/', include('apps.iprs.urls')),

    path('api/asset-tracking/', include('apps.asset_tracking.urls')),

    # Claims REST API endpoints
    path('claims/', include('apps.claims.urls')),

    # SOAP Web Services (Microsoft Dynamics BC compatible)
    path('soap/', include('apps.soap.urls')),

    # API Documentation
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    # Reset password
    path('reset-password/', TemplateView.as_view(template_name='reset_password.html'), name='reset_password'),
    path('plogin/', TemplateView.as_view(template_name='login.html'), name='plogin'),

    # =========================================================
    # EMAIL VERIFICATION ROUTES
    # =========================================================
    # 1. The API endpoint (called by the link in the email)
    #    This validates the token and redirects to the UI page below.
    path('api/auth/verify-email/', verify_email, name='verify_email_api'),

    # 2. The UI Result page (Purple & Gold theme)
    #    We define it both with and without a trailing slash to prevent
    #    Django's APPEND_SLASH from dropping the ?success=... query params.
    path('verify-email/', TemplateView.as_view(template_name='verify_email_result.html'), name='verify_email_result_slash'),
    path('verify-email', TemplateView.as_view(template_name='verify_email_result.html'), name='verify_email_result_noslash'),
]
# Note: I removed the old `path('verify-email/', verify_email, ...)` 
# because that was routing the HTML page directly to the API view, 
# which caused the 404s and redirect loops.

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
