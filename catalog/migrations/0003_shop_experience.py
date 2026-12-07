from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_verified_stock")]
    operations = [
        migrations.AddField(model_name="catalogproduct", name="flash_starts_at", field=models.DateTimeField(null=True, blank=True)),
        migrations.AddField(model_name="catalogproduct", name="flash_ends_at", field=models.DateTimeField(null=True, blank=True)),
        migrations.AddField(model_name="catalogproduct", name="best_seller", field=models.BooleanField(default=False)),
        migrations.AddField(model_name="catalogproduct", name="best_seller_evidence", field=models.CharField(max_length=240, blank=True, help_text="Internal reference to actual sales records supporting this label.")),
        migrations.AddField(model_name="catalogproduct", name="suggested_package", field=models.CharField(max_length=12, blank=True, choices=[("cctv", "CCTV"), ("wifi", "Wi-Fi"), ("access", "Access control"), ("fence", "Electric fence")])),
        migrations.CreateModel(name="CatalogProductReview", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("customer_name", models.CharField(max_length=120)),
            ("rating", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)])),
            ("review_text", models.TextField(max_length=2000)),
            ("purchase_reference", models.CharField(max_length=120, blank=True, help_text="Private invoice or sale reference. Never shown on the website.")),
            ("verified_purchase", models.BooleanField(default=False)),
            ("is_published", models.BooleanField(default=False, help_text="Publish only genuine feedback with permission.")),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("product", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="shop_reviews", to="catalog.catalogproduct")),
        ], options={"ordering": ("-created_at", "-pk"), "constraints": [models.CheckConstraint(condition=models.Q(rating__gte=1, rating__lte=5), name="catalog_review_rating_1_5")]}),
    ]
