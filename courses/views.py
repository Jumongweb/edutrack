from rest_framework import viewsets, permissions
from .models import Course, Enrollment
from .serializers import CourseSerializer, EnrollmentSerializer
from .permissions import IsOwnerOrReadOnly


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def get_queryset(self):
        user = self.request.user
        if user.profile.role == 'teacher':  # teachers see only their courses
            return Course.objects.filter(owner=user)
        return Course.objects.all()  # students see all courses


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.profile.role == 'student':  # students see only their enrollments
            return Enrollment.objects.filter(student=user)
        return Enrollment.objects.filter(course__owner=user)  # teachers see enrollments in their courses

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)
