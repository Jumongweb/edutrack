from rest_framework import serializers
from .models import Assignment, Submission
from courses.models import Enrollment


class AssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = ['id', 'course', 'title', 'description', 'due_date', 'created_at']


class SubmissionSerializer(serializers.ModelSerializer):
    student = serializers.ReadOnlyField(source='student.username')

    class Meta:
        model = Submission
        fields = ['id', 'assignment', 'student', 'content', 'file', 'submitted_at', 'reviewed']
        read_only_fields = ['student', 'submitted_at', 'reviewed']

    def validate(self, attrs):
        request = self.context['request']
        user = request.user
        assignment = attrs.get('assignment')

        enrolled = Enrollment.objects.filter(course=assignment.course, student=user).exists()
        if not enrolled:
            raise serializers.ValidationError("You are not enrolled in this course")

        return attrs
