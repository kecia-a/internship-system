from rest_framework import serializers
from .models import StudentProfile, InternshipRequest


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )
    email = serializers.EmailField(
        source='user.email',
        read_only=True
    )

    class Meta:
        model = StudentProfile
        fields = [
            'id',
            'student_id',
            'full_name',
            'email',
            'gpa',
            'major'
        ]
        extra_kwargs = {
            'student_id': {'validators': []}
        }

    def validate_student_id(self, value):
        request = self.context.get('request')

        profiles = StudentProfile.objects.filter(student_id=value)

        if request and request.user.is_authenticated:
            profiles = profiles.exclude(user=request.user)

        if profiles.exists():
            raise serializers.ValidationError(
                "This student ID is already registered."
            )

        return value

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        return value


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_detail = StudentProfileSerializer(source='student')

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'student_detail',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at'
        ]
        read_only_fields = [
            'student',
            'status',
            'created_at'
        ]

    def create(self, validated_data):
        student_data = validated_data.pop('student')

        request = self.context['request']
        user = request.user

        student, created = StudentProfile.objects.get_or_create(
            user=user,
            defaults=student_data
        )

        if not created:
            for attr, value in student_data.items():
                setattr(student, attr, value)

            student.save()

        internship_request = InternshipRequest.objects.create(
            student=student,
            **validated_data
        )

        return internship_request

    def update(self, instance, validated_data):
        student_data = validated_data.pop('student', None)

        if student_data:
            for attr, value in student_data.items():
                setattr(instance.student, attr, value)

            instance.student.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        return instance

    def validate(self, data):
        start_date = data.get(
            'start_date',
            getattr(self.instance, 'start_date', None)
        )

        end_date = data.get(
            'end_date',
            getattr(self.instance, 'end_date', None)
        )

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                'end_date': 'End date must be strictly after the start date.'
            })

        return data
