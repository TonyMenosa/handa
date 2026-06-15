from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    Adds role, status, department, and phone — matching the
    Laravel version's `users` table extra columns.
    """

    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('operator', 'Operator'),
        ('responder', 'Responder'),
        ('viewer', 'Viewer'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='viewer')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    department = models.CharField(max_length=120, blank=True, null=True)
    phone = models.CharField(max_length=30, blank=True, null=True)

    def is_admin(self):
        return self.role == 'admin'

    def is_operator(self):
        return self.role in ('admin', 'operator')

    def avatar_initials(self):
        parts = self.get_full_name().split() or [self.username]
        return ''.join(p[0] for p in parts[:2]).upper()

    def __str__(self):
        return self.get_full_name() or self.username
