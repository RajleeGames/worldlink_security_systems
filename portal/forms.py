from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone

from enquiries.models import Inquiry

from .models import StaffProfile


User = get_user_model()


class StaffLoginForm(forms.Form):
    identifier = forms.CharField(
        label="Email or username",
        max_length=254,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Email address or username",
                "autocomplete": "username",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        ),
    )
    remember_me = forms.BooleanField(
        label="Keep me signed in",
        required=False,
    )

    error_messages = {
        "invalid_login": "The email, username or password is incorrect.",
        "inactive": "This account is disabled.",
        "portal_inactive": (
            "This staff account has not been activated for the portal."
        ),
    }

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        identifier = cleaned_data.get("identifier", "").strip()
        password = cleaned_data.get("password")

        if not identifier or not password:
            return cleaned_data

        username = identifier

        if "@" in identifier:
            matching_user = (
                User.objects.filter(email__iexact=identifier)
                .order_by("id")
                .first()
            )
            if matching_user:
                username = matching_user.get_username()

        self.user_cache = authenticate(
            request=self.request,
            username=username,
            password=password,
        )

        if self.user_cache is None:
            raise forms.ValidationError(
                self.error_messages["invalid_login"],
                code="invalid_login",
            )

        if not self.user_cache.is_active:
            raise forms.ValidationError(
                self.error_messages["inactive"],
                code="inactive",
            )

        profile, _ = StaffProfile.objects.get_or_create(
            user=self.user_cache
        )

        if self.user_cache.is_superuser:
            profile.role = StaffProfile.ROLE_SUPER_ADMIN
            profile.is_portal_active = True
            profile.save(update_fields=["role", "is_portal_active"])
        elif not profile.is_portal_active:
            raise forms.ValidationError(
                self.error_messages["portal_inactive"],
                code="portal_inactive",
            )

        return cleaned_data

    def get_user(self):
        return self.user_cache


class StaffUserChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        full_name = obj.get_full_name().strip()
        profile = getattr(obj, "staff_profile", None)
        role = profile.get_role_display() if profile else "Staff"
        return f"{full_name or obj.email or obj.username} — {role}"


class InquiryUpdateForm(forms.ModelForm):
    assigned_to = StaffUserChoiceField(
        queryset=User.objects.none(),
        required=False,
        empty_label="Unassigned",
        label="Assigned staff",
    )

    class Meta:
        model = Inquiry
        fields = [
            "status",
            "priority",
            "assigned_to",
            "follow_up_at",
        ]
        labels = {
            "follow_up_at": "Next follow-up",
        }
        widgets = {
            "status": forms.Select(),
            "priority": forms.Select(),
            "follow_up_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["assigned_to"].queryset = (
            User.objects.filter(
                is_active=True,
                staff_profile__is_portal_active=True,
                staff_profile__role__in=[
                    StaffProfile.ROLE_SUPER_ADMIN,
                    StaffProfile.ROLE_SALES_SUPPORT,
                    StaffProfile.ROLE_TECHNICIAN,
                ],
            )
            .select_related("staff_profile")
            .order_by("first_name", "last_name", "username")
        )

        if self.instance and self.instance.follow_up_at:
            self.initial["follow_up_at"] = timezone.localtime(
                self.instance.follow_up_at
            ).strftime("%Y-%m-%dT%H:%M")


class InquiryNoteForm(forms.Form):
    note = forms.CharField(
        label="Internal note",
        max_length=3000,
        widget=forms.Textarea(
            attrs={
                "rows": 4,
                "placeholder": (
                    "Add a call summary, customer response, technical "
                    "finding or next action."
                ),
            }
        ),
    )

    def clean_note(self):
        note = self.cleaned_data["note"].strip()
        if len(note) < 3:
            raise forms.ValidationError("Write a clearer internal note.")
        return note
