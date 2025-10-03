from rest_framework import serializers
from .models import User, Course, Enrollment, Payment
import uuid

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'

class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = '__all__'

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'

class PaymentSimulationSerializer(serializers.Serializer):
    enrollment_id = serializers.IntegerField()

    def create(self, validated_data):
        enrollment = Enrollment.objects.get(id=validated_data['enrollment_id'])
        payment = Payment.objects.create(
            enrollment=enrollment,
            transaction_id=str(uuid.uuid4()),
            status='success',
            amount=enrollment.course.fee
        )
        return payment
