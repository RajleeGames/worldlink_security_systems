from django.db import models
from django.urls import reverse
from django.utils import timezone


class InsightCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Insight categories"

    def __str__(self):
        return self.name


class InsightPost(models.Model):
    category = models.ForeignKey(
        InsightCategory,
        related_name="posts",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)

    excerpt = models.CharField(max_length=300)
    content = models.TextField()

    cover_image = models.ImageField(
        upload_to="insights/",
        blank=True,
        null=True,
    )
    cover_alt_text = models.CharField(
        max_length=180,
        blank=True,
    )

    author_name = models.CharField(
        max_length=120,
        default="WorldLink Team",
    )

    published_at = models.DateTimeField(
        default=timezone.now,
    )

    seo_title = models.CharField(
        max_length=70,
        blank=True,
    )
    seo_description = models.CharField(
        max_length=170,
        blank=True,
    )

    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = [
            "-published_at",
            "-created_at",
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(
            "insights:detail",
            kwargs={"slug": self.slug},
        )

    @property
    def estimated_reading_minutes(self):
        words = len(self.content.split())
        return max(1, round(words / 200))