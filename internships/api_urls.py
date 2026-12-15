"""Lab 06 Part 5: API routes.

These live in their own file because internships/urls.py already holds the
Lab 05 HTML pages, which are mounted under /requests/.
"""
from django.urls import path

from .views import InternshipRequestDetailView, InternshipRequestListCreateView
from .views_apiview import InternshipRequestListAPIView

urlpatterns = [
    path('api/v1/internships/', InternshipRequestListCreateView.as_view(),
         name='internship-list-create'),
    path('api/v1/internships/<int:pk>/', InternshipRequestDetailView.as_view(),
         name='internship-detail'),
    # Part 3 APIView version of the list/create endpoint, for comparison.
    path('api/v1/apiview/internships/', InternshipRequestListAPIView.as_view(),
         name='internship-list-apiview'),
]
