"""
Opportunities API URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    # Feed and list endpoints
    path('feed/', views.opportunities_feed, name='opportunities-feed'),
    path('jobs/', views.JobPostListView.as_view(), name='job-list'),
    path('jobs/<slug:slug>/', views.JobPostDetailView.as_view(), name='job-detail'),
    path('my-jobs/', views.MyJobPostsView.as_view(), name='my-jobs'),
    path('my-jobs/<int:pk>/', views.MyJobPostDetailView.as_view(), name='my-job-detail'),
    
    # Application endpoints
    path('jobs/<slug:slug>/apply/', views.JobApplicationCreateView.as_view(), name='job-apply'),
    path('my-applications/', views.MyApplicationsView.as_view(), name='my-applications'),
    path('jobs/<slug:slug>/applicants/', views.JobApplicantsView.as_view(), name='job-applicants'),
    path('jobs/<slug:slug>/applicant-board/', views.applicant_board, name='applicant-board'),
    path('applications/<int:application_id>/status/', views.update_application_status, name='update-application-status'),
]
