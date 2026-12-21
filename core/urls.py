from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from home import views

urlpatterns = [
    path("", views.dashboard, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("create/", views.create_resume, name="create_resume"),
    path("edit/<int:id>/", views.edit_resume, name="edit_resume"),
    path("duplicate/<int:id>/", views.duplicate_resume, name="duplicate_resume"),
    path("delete/<int:id>/", views.delete_resume, name="delete_resume"),
    path("resume/<int:id>/", views.gen_resume, name="resume"),
    path("resume/<int:id>/download/", views.download_resume, name="download_resume"),
    path("preview/<int:id>/", views.preview_resume, name="preview_resume"),
    path("r/<slug:slug>/", views.public_resume, name="public_resume"),
    path("resume/<slug:slug>/", views.public_resume, name="public_resume_legacy"),
    path("templates/", views.select_template, name="select_template"),
    path(
        "api/generate-summary/", views.generate_ai_summary, name="generate_ai_summary"
    ),
    path(
        "generate-summary/",
        views.generate_ai_summary,
        name="generate_ai_summary_legacy",
    ),
    path(
        "api/ats-score/<int:id>/", views.calculate_ats_score, name="calculate_ats_score"
    ),
    path(
        "login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("admin/", admin.site.urls),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
