from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.TextChoices):
    STUDENT = "student", _("student")
    INSTRUCTOR = "instructor", _("instructor")
    STAFF = "staff", _("staff")


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    full_name = models.CharField(max_length=300, blank=True, null=True)
    role = models.CharField(
        max_length=12, choices=Role.choices, default=Role.STUDENT
    )
    avatar = models.ImageField(
        upload_to="profile_avatars/", blank=True, null=True
    )
    location = models.CharField(max_length=200, blank=True, null=True)
    course_enrolled = models.PositiveIntegerField(default=0, editable=False)
    course_complated = models.PositiveIntegerField(default=0, editable=False)
    ratting = models.DecimalField(
        max_digits=3, decimal_places=3, blank=True, null=True, editable=False
    )
    github_link = models.URLField(blank=True, null=True)
    linkedin_link = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class meta:
        verbose_name = "پروفایل"
        verbose_name_plural = "پروفایل ها"
        ordering = ("created_at",)

    def __str__(self):
        return self.full_name
