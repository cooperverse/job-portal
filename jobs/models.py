from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    USER_TYPES = (
        ('recruiter', 'Recruiter'),
        ('jobseeker', 'Job Seeker'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    display_name = models.CharField(max_length=100)
    user_type = models.CharField(max_length=20, choices=USER_TYPES)

    company_name = models.CharField(max_length=100, blank=True)
    company_info = models.TextField(blank=True)
    
    skills = models.CharField(max_length=300, blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True)

    def skill_list(self):
        return [s.strip().lower() for s in self.skills.split(',') if s.strip()]

    def __str__(self):
        return self.display_name


class Job(models.Model):
    recruiter = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    openings = models.IntegerField(default=1)
    category = models.CharField(max_length=100)
    description = models.TextField()
    skills = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    def skill_list(self):
        return [s.strip().lower() for s in self.skills.split(',') if s.strip()]

    def __str__(self):
        return self.title


class Application(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    jobseeker = models.ForeignKey(User, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.jobseeker.username} -> {self.job.title}'
