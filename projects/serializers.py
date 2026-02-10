from rest_framework import serializers
from .models import Project
from tasks.models import Task
from tasks.serializers import TaskSerializer

class ProjectSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, required=False)

    class Meta:
        model = Project
        fields = ('id', 'user', 'title', 'description', 'technology', 'created_at', 'tasks')
        read_only_fields = ('user', 'created_at',)

    def create(self, validated_data):
        tasks_data = validated_data.pop('tasks', [])
        request = self.context.get('request')
        project = Project.objects.create(user=request.user, **validated_data)

        for task_data in tasks_data:
            Task.objects.create(project=project, **task_data)

        return project

    def update(self, instance, validated_data):
        tasks_data = validated_data.pop('tasks', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if tasks_data is not None:
            existing_tasks = {task.id: task for task in instance.tasks.all()}
            seen_ids = set()

            for task_data in tasks_data:
                task_id = task_data.get('id')

                if task_id is not None and task_id in existing_tasks:
                    task = existing_tasks[task_id]
                    seen_ids.add(task_id)

                    for attr, value in task_data.items():
                        if attr == 'id':
                            continue
                        setattr(task, attr, value)
                    task.save()
                else:
                    task = Task.objects.create(project=instance, **{k: v for k, v in task_data.items() if k != 'id'})
                    seen_ids.add(task.id)

            for task_id, task in existing_tasks.items():
                if task_id not in seen_ids:
                    task.delete()

        return instance