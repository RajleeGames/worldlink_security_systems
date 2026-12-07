from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0006_certification_created_at_certification_updated_at_and_more")]
    operations = [
        migrations.AddField(model_name="certification", name="brand", field=models.CharField(max_length=30, choices=[('dahua', 'Dahua'), ('hikvision', 'Hikvision'), ('navtelecom', 'Navtelecom'), ('mikrotik', 'MikroTik'), ('cisco', 'Cisco')], blank=True)),
        migrations.AddField(model_name="certification", name="holder", field=models.CharField(max_length=180, blank=True, help_text="Exact credential holder; publish with permission.")),
        migrations.AddField(model_name="certification", name="credential_number", field=models.CharField(max_length=100, blank=True, help_text="Optional public reference; no confidential identifiers.")),
        migrations.AddField(model_name="certification", name="issued_on", field=models.DateField(blank=True, null=True)),
        migrations.AddField(model_name="certification", name="expires_on", field=models.DateField(blank=True, null=True)),
        migrations.AddField(model_name="certification", name="description", field=models.TextField(blank=True, help_text="Describe the exact scope of this credential.")),
        migrations.AddField(model_name="certification", name="verification_url", field=models.URLField(max_length=1000, blank=True, help_text="Public manufacturer verification link, if available.")),
        migrations.AddField(model_name="certification", name="document_image", field=models.ImageField(upload_to="certifications/documents/", blank=True, help_text="Public certificate image; redact sensitive details before upload.")),
    ]
