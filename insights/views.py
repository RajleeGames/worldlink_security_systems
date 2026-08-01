from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import InsightCategory, InsightPost


def insight_list(request):
    posts = (
        InsightPost.objects
        .filter(
            is_published=True,
            published_at__lte=timezone.now(),
        )
        .select_related("category")
    )

    active_category = request.GET.get(
        "category",
        "",
    ).strip()

    if active_category:
        posts = posts.filter(
            category__slug=active_category,
            category__is_active=True,
        )

    categories = InsightCategory.objects.filter(
        is_active=True,
    )

    return render(
        request,
        "insights/list.html",
        {
            "posts": posts,
            "categories": categories,
            "active_category": active_category,
        },
    )


def insight_detail(request, slug):
    post = get_object_or_404(
        InsightPost.objects.select_related("category"),
        slug=slug,
        is_published=True,
        published_at__lte=timezone.now(),
    )

    related_posts = (
        InsightPost.objects
        .filter(
            is_published=True,
            published_at__lte=timezone.now(),
        )
        .exclude(pk=post.pk)
        .select_related("category")
    )

    if post.category_id:
        related_posts = related_posts.filter(
            category=post.category,
        )

    return render(
        request,
        "insights/detail.html",
        {
            "post": post,
            "related_posts": related_posts[:3],
        },
    )