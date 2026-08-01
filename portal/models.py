from django.conf import settings
from django.db import models


class StaffProfile(models.Model):
    ROLE_SUPER_ADMIN = "super_admin"
    ROLE_SALES_SUPPORT = "sales_support"
    ROLE_TECHNICIAN = "technician"
    ROLE_CONTENT_MANAGER = "content_manager"

    ROLE_CHOICES = [
        (ROLE_SUPER_ADMIN, "Super Admin"),
        (ROLE_SALES_SUPPORT, "Sales & Customer Support"),
        (ROLE_TECHNICIAN, "Technician"),
        (ROLE_CONTENT_MANAGER, "Content Manager"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="staff_profile",
    )
    role = models.CharField(
        max_length=40,
        choices=ROLE_CHOICES,
        default=ROLE_SALES_SUPPORT,
        db_index=True,
    )
    job_title = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    profile_photo = models.ImageField(
        upload_to="staff/",
        blank=True,
        null=True,
    )
    is_portal_active = models.BooleanField(
        default=False,
        help_text=(
            "Only active staff members can sign in "
            "to the WorldLink staff portal."
        ),
    )
    last_portal_login = models.DateTimeField(
        null=True,
        blank=True,
        editable=False,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__first_name", "user__username"]
        verbose_name = "Staff profile"
        verbose_name_plural = "Staff profiles"

    @property
    def display_name(self):
        full_name = self.user.get_full_name().strip()
        return full_name or self.user.email or self.user.username

    @property
    def initials(self):
        words = self.display_name.split()
        if len(words) >= 2:
            return f"{words[0][0]}{words[1][0]}".upper()
        return self.display_name[:2].upper()

    @property
    def can_view_enquiries(self):
        return (
            self.user.is_superuser
            or self.role
            in {
                self.ROLE_SUPER_ADMIN,
                self.ROLE_SALES_SUPPORT,
                self.ROLE_TECHNICIAN,
            }
        )

    @property
    def can_view_all_enquiries(self):
        return (
            self.user.is_superuser
            or self.role
            in {
                self.ROLE_SUPER_ADMIN,
                self.ROLE_SALES_SUPPORT,
            }
        )

    @property
    def can_manage_enquiries(self):
        return self.can_view_all_enquiries

    @property
    def can_add_enquiry_notes(self):
        return self.can_view_enquiries

    @property
    def can_view_quotations(self):
        return (
            self.user.is_superuser
            or self.role
            in {
                self.ROLE_SUPER_ADMIN,
                self.ROLE_SALES_SUPPORT,
                self.ROLE_TECHNICIAN,
            }
        )

    @property
    def can_manage_quotations(self):
        return (
            self.user.is_superuser
            or self.role
            in {
                self.ROLE_SUPER_ADMIN,
                self.ROLE_SALES_SUPPORT,
            }
        )

    @property
    def can_manage_quotation_defaults(self):
        return (
            self.user.is_superuser
            or self.role == self.ROLE_SUPER_ADMIN
        )

    @property
    def can_manage_technical_work(self):
        return (
            self.user.is_superuser
            or self.role
            in {
                self.ROLE_SUPER_ADMIN,
                self.ROLE_TECHNICIAN,
            }
        )

    @property
    def can_manage_content(self):
        return (
            self.user.is_superuser
            or self.role
            in {
                self.ROLE_SUPER_ADMIN,
                self.ROLE_CONTENT_MANAGER,
            }
        )

    @property
    def can_manage_staff(self):
        return (
            self.user.is_superuser
            or self.role == self.ROLE_SUPER_ADMIN
        )

    def __str__(self):
        return f"{self.display_name} — {self.get_role_display()}"
