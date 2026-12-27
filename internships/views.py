from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend

from .models import StudentProfile, InternshipRequest
from .serializers import StudentProfileSerializer, InternshipRequestSerializer
from .permissions import IsStudentOrReadOnly


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related(
        'student__user'
    ).all()

    serializer_class = InternshipRequestSerializer

    permission_classes = [IsStudentOrReadOnly]

    filter_backends = [DjangoFilterBackend, SearchFilter]

    filterset_fields = ['status']

    search_fields = ['company_name']

    @action(detail=True, methods=['post'], url_path='approve')
    def approve_request(self, request, pk=None):
        internship_req = self.get_object()

        internship_req.status = 'APPROVED'
        internship_req.save()

        serializer = self.get_serializer(internship_req)

        return Response({
            "message": "Internship request successfully approved.",
            "data": serializer.data
        }, status=status.HTTP_200_OK)
