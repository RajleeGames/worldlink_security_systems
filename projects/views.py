from django.shortcuts import get_object_or_404, render
from .models import Project


def project_list(request):
    projects = Project.objects.filter(is_active=True)
    return render(request, "projects/project_list.html", {"projects": projects})


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, is_active=True)
    return render(request, "projects/project_detail.html", {"project": project})
