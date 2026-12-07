from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0009_warrantyrecord"), ("catalog", "0001_initial")]
    operations = [
        migrations.CreateModel(name='SeasonalCampaign', fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ('title', models.CharField(max_length=120, default="December & New Year 2027")),
            ('title_sw', models.CharField(max_length=120, blank=True)),
            ('eyebrow', models.CharField(max_length=50, default="Seasonal offers")),
            ('eyebrow_sw', models.CharField(max_length=50, blank=True)),
            ('subtitle', models.CharField(max_length=180, default="Special savings on selected security and networking equipment.")),
            ('subtitle_sw', models.CharField(max_length=180, blank=True)),
            ('button_label', models.CharField(max_length=35, default="View offers")),
            ('button_label_sw', models.CharField(max_length=35, blank=True)),
            ('theme', models.CharField(max_length=12, choices=[("emerald", "Emerald & gold"), ("black", "Black & gold"), ("blue", "Corporate blue")], default="emerald")),
            ('background_image', models.ImageField(upload_to="campaigns/backgrounds/", blank=True, help_text="Optional wide decorative artwork; text stays separate and readable.")),
            ('starts_at', models.DateTimeField()),
            ('ends_at', models.DateTimeField()),
            ('is_active', models.BooleanField(default=False, help_text="Enable only after confirming the offers and campaign dates.")),
            ('show_banner', models.BooleanField(default=True)),
            ('show_home', models.BooleanField(default=True)),
            ('show_countdown', models.BooleanField(default=False)),
            ('allow_dismiss', models.BooleanField(default=True)),
            ('products', models.ManyToManyField("catalog.CatalogProduct", blank=True, related_name="seasonal_campaigns", help_text="Select existing products. Their live catalogue price and availability will be shown; no separate promotional price is applied.")),
            ('updated_at', models.DateTimeField(auto_now=True))
        ], options={'ordering': ('-starts_at', '-pk'), 'verbose_name': 'Seasonal campaign', 'verbose_name_plural': 'Seasonal campaigns'}),
        migrations.CreateModel(name='CampaignPackage', fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ('campaign', models.ForeignKey("core.SeasonalCampaign", on_delete=models.CASCADE, related_name="packages")),
            ('kind', models.CharField(max_length=12, choices=[("cctv4", "4-camera CCTV"), ("cctv8", "8-camera CCTV"), ("cctv16", "16-camera CCTV"), ("wifi", "Wi-Fi business"), ("access", "Access control"), ("fence", "Electric fence")])),
            ('title', models.CharField(max_length=120)),
            ('description', models.TextField(max_length=700, blank=True, help_text="Describe actual package scope and exclusions; do not promise unconfirmed equipment or discounts.")),
            ('image', models.ImageField(upload_to="campaigns/packages/", blank=True)),
            ('order', models.PositiveIntegerField(default=0)),
            ('is_active', models.BooleanField(default=True))
        ], options={'ordering': ('order', 'pk')}),
    ]
