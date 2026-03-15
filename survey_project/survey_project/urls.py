from django.contrib import admin
from django.urls import path
from surveys import views as sv
from accounts import views as av

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', sv.home, name='home'),
    path('surveys/<int:pk>/', sv.survey_detail, name='survey_detail'),
    path('surveys/create/', sv.create_survey, name='create_survey'),
    path('my-surveys/', sv.my_surveys, name='my_surveys'),
    path('participated/', sv.participated_surveys, name='participated'),
    path('register/', av.register, name='register'),
    path('accounts/login/', av.login_view, name='login'),
    path('accounts/logout/', av.logout_view, name='logout'),
    path('surveys/<int:pk>/delete/', sv.delete_survey, name='delete_survey'),
]