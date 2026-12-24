from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('upload/', views.upload_resume, name='upload_resume'),
    path('result/<int:resume_id>/', views.result, name='result'),
    path('history/', views.history_view, name='history'),
    path('delete/<int:resume_id>/', views.delete_resume, name='delete_resume'),
    path('download-pdf/<int:resume_id>/', views.download_pdf_report, name='download_pdf_report'),
]