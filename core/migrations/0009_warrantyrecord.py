import uuid
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0008_sitesettings_local_visibility")]
    operations = [
        migrations.CreateModel(name="WarrantyRecord", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("code", models.UUIDField(default=uuid.uuid4, unique=True, editable=False)),
            ("equipment", models.CharField(max_length=180, help_text="Public equipment or service description; do not include customer details.")),
            ("starts_on", models.DateField()), ("ends_on", models.DateField()),
            ("revoked", models.BooleanField(default=False)),
            ("internal_reference", models.CharField(max_length=180, blank=True)),
            ("internal_notes", models.TextField(blank=True)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("updated_at", models.DateTimeField(auto_now=True)),
        ], options={"ordering": ["-created_at"], "constraints": [models.CheckConstraint(condition=models.Q(ends_on__gte=models.F("starts_on")), name="wl_warranty_dates_valid")]})
    ]
