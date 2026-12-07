from django.db import migrations, models
from core.review_links import validate_review_url


class Migration(migrations.Migration):
    dependencies = [("core", "0007_certification_public_details")]
    operations = [
        migrations.AddField(model_name="sitesettings", name="street_address", field=models.CharField(max_length=220, blank=True, help_text="Exact street/building for structured data, if publicly available. Do not invent an address.")),
        migrations.AddField(model_name="sitesettings", name="google_review_url", field=models.URLField(max_length=1000, blank=True, validators=[validate_review_url], help_text="Paste the Google Business Profile review link. Leave empty to hide review features.")),
    ]
