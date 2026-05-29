from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from myapp import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Public URLs
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.signout, name='logout'),
    path('register_citizen/', views.register_citizen, name='register_citizen'),
    path('register_rescue_center/', views.register_rescue_center, name='register_rescue_center'),

    # Admin URLs
    path('admin_home/', views.admin_home, name='admin_home'),
    path('admin_manage_districts/', views.admin_manage_districts, name='admin_manage_districts'),
    path('admin_manage_centers/', views.admin_manage_centers, name='admin_manage_centers'),
    path('admin_view_reports/', views.admin_view_reports, name='admin_view_reports'),
    path('admin_manage_guidelines/', views.admin_manage_guidelines, name='admin_manage_guidelines'),
    path('admin_add_guideline/', views.admin_add_guideline, name='admin_add_guideline'),

    # Rescue Center URLs
    path('center_home/', views.center_home, name='center_home'),
    path('center_view_reports/', views.center_view_reports, name='center_view_reports'),
    path('center_update_report/<int:report_id>/', views.center_update_report, name='center_update_report'),
    path('center_manage_teams/', views.center_manage_teams, name='center_manage_teams'),

    # Citizen URLs
    path('citizen_home/', views.citizen_home, name='citizen_home'),
    path('citizen_report_emergency/', views.citizen_report_emergency, name='citizen_report_emergency'),
    path('citizen_my_reports/', views.citizen_my_reports, name='citizen_my_reports'),
    path('citizen_view_guidelines/', views.citizen_view_guidelines, name='citizen_view_guidelines'),
    path('citizen_view_centers_map/', views.citizen_view_centers_map, name='citizen_view_centers_map'),
    
    # Notifications
    path('get_notifications/', views.get_notifications, name='get_notifications'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
