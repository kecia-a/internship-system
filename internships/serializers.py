# internships/serializers.py
from rest_framework import serializers
from .models import InternshipRequest
from accounts.models import CustomUser


class StudentNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'role']


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentNestedSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at'
        ]

        read_only_fields = [
            'id',
            'student',
            'status',
            'created_at'
        ]

    # Challenge C: Validate internship dates
    def validate(self, data):
        start_date = data.get(
            'start_date',
            getattr(self.instance, 'start_date', None)
        )

        end_date = data.get(
            'end_date',
            getattr(self.instance, 'end_date', None)
        )

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError({
                'end_date': 'End date must be later than start date.'
            })

        return data
