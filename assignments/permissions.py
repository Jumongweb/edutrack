from rest_framework import permissions
from courses.models import Enrollment

class IsCourseOwner(permissions.BasePermission):
    """Allow only teachers who own the course to manage its assignments."""

    def has_object_permission(self, request, view, obj):
        # obj is an Assignment
        return obj.course.teacher == request.user


class IsEnrolledStudent(permissions.BasePermission):
    """Allow only students enrolled in the course to access."""

    def has_object_permission(self, request, view, obj):
        # obj can be Assignment or Submission
        return Enrollment.objects.filter(course=obj.course, student=request.user).exists()
