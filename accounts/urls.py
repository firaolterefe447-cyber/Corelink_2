from django.urls import path
from . import views

urlpatterns =[
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path('privacy/toggle/', views.toggle_privacy, name='toggle_privacy'),
    path('deactivate/', views.deactivate_account, name='deactivate_account'),
    path('join/', views.join_gate_view, name='join_gate'),
    path('join/expert/', views.apply_expert_view, name='apply_expert'),
    path('join/visionary/', views.apply_visionary_view, name='apply_visionary'),
    path('join/founder/', views.apply_founder_view, name='apply_founder'),
    path('join/volunteer/', views.apply_contributor_view, name='apply_contributor'),
    path('join/success/', views.application_success_view, name='application_success'),
]