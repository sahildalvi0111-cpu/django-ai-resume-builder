from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
import uuid


class Resume(models.Model):
    TEMPLATE_CHOICES = [
        
        ('modern', 'Modern Navy Sidebar'),
        ('amber_grid', 'Amber Executive'),
        ('editorial_circle', 'Editorial Circle'),
        ('ats_classic', 'ATS Corporate Clean'),
        ('cyan_sidebar', 'Cyan IT Sidebar'),
        ('emerald_wave', 'Emerald Fresh'),
        ('charcoal_banner', 'Charcoal Executive'),
        ('classic', 'Classic'),
        ('minimal', 'Minimal'),
    ]
    

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="resumes", null=True, blank=True
    )
    name = models.CharField(max_length=100)
    job_title = models.CharField(
        max_length=120, blank=True, default="Software Developer"
    )
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=200, blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    summary = models.TextField(blank=True)
    languages = models.CharField(max_length=200, blank=True)
    photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)
    template = models.CharField(
        max_length=20, choices=TEMPLATE_CHOICES, default="modern"
    )
    accent_color = models.CharField(max_length=20, default="#2563eb")
    slug = models.SlugField(unique=True, blank=True, null=True)
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or f"resume-{uuid.uuid4().hex[:6]}"
            slug = base_slug
            counter = 1
            while Resume.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.template})"


class Education(models.Model):
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="educations",
        null=True,
        blank=True,
    )
    institution = models.CharField(max_length=255)
    degree = models.CharField(max_length=100, blank=True)
    field = models.CharField(max_length=255, blank=True)
    graduation_year = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-graduation_year"]

    def __str__(self):
        return f"{self.institution} - {self.degree}"


class Experience(models.Model):
    resume = models.ForeignKey(
        Resume,
        on_delete=models.CASCADE,
        related_name="experiences",
        null=True,
        blank=True,
    )
    role = models.CharField(max_length=255)
    company = models.CharField(max_length=255)
    start_year = models.IntegerField(blank=True, null=True)
    end_year = models.IntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-start_year"]

    def __str__(self):
        return f"{self.role} at {self.company}"


class Skill(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Project(models.Model):
    resume = models.ForeignKey(
        Resume, on_delete=models.CASCADE, related_name="projects"
    )
    title = models.CharField(max_length=255)
    tech_stack = models.CharField(max_length=200, blank=True)
    live_link = models.URLField(blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)

    def __str__(self):
        return self.user.username
