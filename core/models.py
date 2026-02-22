from django.db import models
from django.utils import timezone


class University(models.Model):
    name         = models.CharField(max_length=200)
    website_url  = models.URLField(max_length=500)
    last_checked = models.DateTimeField(null=True, blank=True)
    content_hash = models.CharField(max_length=64, blank=True)

    class Meta:
        verbose_name_plural = "Universities"
        ordering = ['name']

    def __str__(self):
        return self.name

    def opportunity_count(self):
        return self.opportunity_set.count()


CATEGORY_CHOICES = [
    ('internship',   'Internship'),
    ('scholarship',  'Scholarship'),
    ('fellowship',   'Fellowship'),
    ('research',     'Research'),
    ('other',        'Other'),
]


class Opportunity(models.Model):
    university   = models.ForeignKey(University, on_delete=models.CASCADE)
    title        = models.CharField(max_length=500)
    description  = models.TextField(blank=True)
    link         = models.URLField(max_length=1000, unique=True)
    date_posted  = models.CharField(max_length=100, blank=True)
    scraped_at   = models.DateTimeField(default=timezone.now)
    is_new       = models.BooleanField(default=True)
    category     = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default='other'
    )

    class Meta:
        verbose_name_plural = "Opportunities"
        ordering = ['-scraped_at']

    def __str__(self):
        return f"{self.title} — {self.university.name}"


class ScrapeLog(models.Model):
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed',  'Failed'),
        ('no_change', 'No Change'),
    ]

    university = models.ForeignKey(University, on_delete=models.CASCADE)
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='success')
    timestamp  = models.DateTimeField(default=timezone.now)
    message    = models.TextField(blank=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.status.upper()}] {self.university.name} @ {self.timestamp:%Y-%m-%d %H:%M}"
