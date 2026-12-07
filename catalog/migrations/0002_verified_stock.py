from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [
        migrations.AddField(model_name="catalogproduct", name="stock_quantity", field=models.PositiveIntegerField(null=True, blank=True, help_text="Actual available stock, counted by staff. Leave blank if unknown.")),
        migrations.AddField(model_name="catalogproduct", name="stock_verified_at", field=models.DateTimeField(null=True, blank=True, editable=False, help_text="Time the quantity was last confirmed by staff.")),
    ]
