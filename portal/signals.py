from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import StaffProfile


User = get_user_model()


@receiver(post_save, sender=User)
def create_or_update_staff_profile(
    sender,
    instance,
    created,
    **kwargs,
):
    profile, _ = StaffProfile.objects.get_or_create(user=instance)
    fields_to_update = []

    if instance.is_superuser:
        if profile.role != StaffProfile.ROLE_SUPER_ADMIN:
            profile.role = StaffProfile.ROLE_SUPER_ADMIN
            fields_to_update.append("role")

        if not profile.is_portal_active:
            profile.is_portal_active = True
            fields_to_update.append("is_portal_active")

    if fields_to_update:
        profile.save(update_fields=fields_to_update)
