from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Project(models.Model):
  user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
  title = models.CharField(max_length=200)
  description = models.TextField()
  technology = models.CharField(max_length=200)
  created_at = models.DateTimeField(auto_now_add=True)