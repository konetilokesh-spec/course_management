from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Sum
from .models import Course, Enrollment, Payment
from .serializers import CourseSerializer, EnrollmentSerializer, PaymentSimulationSerializer
from .permissions import IsAdmin, IsInstructor, IsStudent  # Defined below
import logging

logger = logging.getLogger(__name__)

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'destroy']:
            return [IsInstructor()]
        elif self.action in ['approve', 'reports']:
            return [IsAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)
        logger.info(f"Course created by {self.request.user.username}")

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        course = self.get_object()
        course.is_approved = True
        course.save()
        logger.info(f"Course {course.title} approved by {request.user.username}")
        return Response({'status': 'approved'})

    @action(detail=False, methods=['get'])
    def reports(self, request):
        reports = Course.objects.annotate(
            enrollments=Count('enrollment'),
            revenue=Sum('enrollment__payment__amount'),
            active=Count('enrollment', filter=models.Q(enrollment__progress__in=['not_started', 'in_progress'])),
            completed=Count('enrollment', filter=models.Q(enrollment__progress='completed'))
        ).values('title', 'enrollments', 'revenue', 'active', 'completed')
        return Response(reports)

class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [IsStudent]

    def perform_create(self, serializer):
        course = serializer.validated_data['course']
        if not course.is_approved:
            raise CustomValidationError("Course not approved")
        serializer.save(student=self.request.user)
        logger.info(f"Enrollment by {self.request.user.username} in {course.title}")

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        enrollment = self.get_object()
        serializer = PaymentSimulationSerializer(data={'enrollment_id': enrollment.id})
        if serializer.is_valid():
            payment = serializer.save()
            logger.info(f"Payment simulated for enrollment {enrollment.id}")
            return Response({'transaction_id': payment.transaction_id, 'status': payment.status})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
