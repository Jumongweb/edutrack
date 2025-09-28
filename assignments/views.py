from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied
from .models import Assignment, Submission
from .serializers import AssignmentSerializer, SubmissionSerializer
from courses.models import Enrollment


class AssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = AssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.role == 'teacher':
            # Teacher sees assignments for courses they own
            return Assignment.objects.filter(course__owner=user)
        # Student sees assignments in enrolled courses
        return Assignment.objects.filter(course__enrollments__student=user)

    def perform_create(self, serializer):
        user = self.request.user
        if not (hasattr(user, 'profile') and user.profile.role == 'teacher'):
            raise PermissionDenied("Only teachers can create assignments.")
        course = serializer.validated_data['course']
        if course.owner != user:
            raise PermissionDenied("You can only create assignments for your own courses.")
        serializer.save()


class SubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = SubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'profile') and user.profile.role == 'teacher':
            # Teacher sees submissions for their courses
            return Submission.objects.filter(assignment__course__owner=user)
        # Student sees their own submissions
        return Submission.objects.filter(student=user)

    def perform_create(self, serializer):
        user = self.request.user

        if not (hasattr(user, 'profile') and user.profile.role == 'student'):
            raise PermissionDenied("Only students can submit.")

        assignment = serializer.validated_data['assignment']

        if not Enrollment.objects.filter(course=assignment.course, student=user).exists():
            raise PermissionDenied("You must be enrolled in this course to submit.")

        if Submission.objects.filter(assignment=assignment, student=user).exists():
            raise PermissionDenied("You have already submitted for this assignment.")

        serializer.save(student=user)
