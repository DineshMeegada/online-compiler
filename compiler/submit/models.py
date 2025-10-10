from django.db import models

# Create your models here.
class CodeSubmission(models.Model):
    language = models.CharField(max_length=100)
    code = models.TextField()
    input_data = models.TextField(blank=True, null=True)
    output_data = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)