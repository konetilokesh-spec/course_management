from django.test import TestCase

# Create your tests here.
import pytest
from rest_framework.test import APIClient
from .models import User, Course

@pytest.mark.django_db
def test_create_course():
    client = APIClient()
    user = User.objects.create_user(username='instructor', password='pass', role='instructor')
    client.force_authenticate(user)
    response = client.post('/api/courses/', {'title': 'Test Course', 'description': 'Desc', 'duration': 10, 'fee': 100, 'category': 'Tech'})
    assert response.status_code == 201
