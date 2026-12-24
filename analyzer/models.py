from django.db import models
from django.contrib.auth.models import User


class ResumeUpload(models.Model):
    ROLE_CHOICES = [
        ('python developer', 'Python Developer'),
        ('frontend developer', 'Frontend Developer'),
        ('data analyst', 'Data Analyst'),
        ('full stack developer', 'Full Stack Developer'),
        ('software developer', 'Software Developer'),
        ('ai/ml engineer', 'AI/ML Engineer')
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    target_role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    resume_file = models.FileField(upload_to='resumes/')
    extracted_text = models.TextField(blank=True, null=True)
    skills_found = models.TextField(blank=True, null=True)
    missing_skills = models.TextField(blank=True, null=True)
    score = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.name} - {self.target_role}"