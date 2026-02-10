from projects.models import Project
from django.db.models import Q
from rest_framework import viewsets, permissions
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from .serializers import ProjectSerializer


class ProjectPagination(PageNumberPagination):
    page_size = 5

    def get_paginated_response(self, data):
        return Response({'data': data, 'total': self.page.paginator.count})


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all().prefetch_related('tasks')
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ProjectSerializer
    pagination_class = ProjectPagination

    def get_queryset(self):
        queryset = Project.objects.filter(user=self.request.user).prefetch_related('tasks')
        search_term = self.request.query_params.get('searchTerm')
        technology = self.request.query_params.get('technology')

        if search_term:
            queryset = queryset.filter(
                Q(title__icontains=search_term) | Q(description__icontains=search_term)
            )

        if technology:
            queryset = queryset.filter(technology__icontains=technology)

        return queryset