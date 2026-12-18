from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from django_resized import ResizedImageField
from auditlog.registry import auditlog
from auditlog.models import AuditlogHistoryField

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
    full_name = models.CharField(max_length=300, blank=True, default="")
    role = models.CharField(
        max_length=12, choices=Role.choices, default=Role.STUDENT
    )
    avatar = ResizedImageField(
        size=[256, 256],
        quality=75,
        upload_to="profile_avatars/",
        force_format="JPEG",
        null=True,
        blank=True,
    )
    location = models.CharField(max_length=200, blank=True, null=True)
    course_enrolled = models.PositiveIntegerField(default=0, editable=True)
    course_completed = models.PositiveIntegerField(default=0, editable=True)
    rating = models.DecimalField(
        max_digits=3, decimal_places=2, blank=True, null=True, editable=True
    )
    github_link = models.URLField(blank=True, null=True)
    linkedin_link = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    history = AuditlogHistoryField()




    class Meta:
        verbose_name = "پروفایل"
        verbose_name_plural = "پروفایل ها"
        ordering = ("created_at",)

    def __str__(self):
        # full_name NULL/boş olabilir; __str__ her zaman string döndürmeli.
        return self.full_name or f"Profile #{self.pk}"


auditlog.register(Profile)