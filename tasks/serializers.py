from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Task
        fields = ('id', 'title', 'is_done', 'created_at')
        read_only_fields = ('created_at',)
