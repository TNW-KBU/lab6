"""Lab 06 Part 3: the same list/create endpoint written by hand with APIView.

Kept for comparison with the Generic Views in views.py.
Served at /api/v1/apiview/internships/.
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


class InternshipRequestListAPIView(APIView):
    def get(self, request):
        requests = InternshipRequest.objects.select_related('student')
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = InternshipRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
