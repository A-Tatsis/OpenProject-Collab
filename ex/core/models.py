from django.db import models
from django.contrib.auth.models import AbstractUser


class Skill(models.Model):
    name = models.CharField(max_length=50, unique=True)


    def __str__(self):
        return self.name


class User(AbstractUser):
    # username, email, first_name, last_name already present
    age = models.PositiveIntegerField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    residence = models.CharField(max_length=100, blank=True)
    skills = models.ManyToManyField(Skill, blank=True)


    def __str__(self):
        return self.username


class Project(models.Model):
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="projects_created"
    )
    project_name = models.CharField(max_length=255)
    description = models.TextField()
    maximum_collaborators = models.PositiveIntegerField(default=1)
    collaborators = models.ManyToManyField(
        User,
        related_name="projects_contributed",
        blank=True
    )
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.project_name



class CollaborationRequest(models.Model):
    STATUS_CHOICES = [('P', 'Pending'), ('A', 'Accepted'), ('D', 'Declined')]
    project = models.ForeignKey(Project, related_name='requests', on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name='requests_made', on_delete=models.CASCADE)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='P')
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        unique_together = ('project', 'user')


    def __str__(self):
        return f"{self.user} -> {self.project} [{self.status}]"
