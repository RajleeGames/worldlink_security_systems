from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0010_seasonal_campaign")]
    operations = [
        migrations.CreateModel(
            name="WebsiteTranslation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("source", models.TextField(help_text="Exact original public English text. Whitespace is normalized.")),
                ("source_hash", models.CharField(max_length=64, unique=True, editable=False)),
                ("swahili", models.TextField(blank=True, help_text="Reviewed Kiswahili translation. Leave blank to retain English.")),
                ("is_active", models.BooleanField(default=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ("id",), "verbose_name": "Website translation", "verbose_name_plural": "Website translations"},
        ),
    ]
