from django.db import models
from django.core.files.storage import default_storage

# Create your models here.
class Testimonials(models.Model):
    comment = models.TextField()
    user = models.CharField(max_length=300, blank=True)
    title = models.CharField(max_length=300, blank=True)

class Results(models.Model):
    name = models.CharField(max_length=300)
    image = models.ImageField(upload_to='results')

    def delete(self, *args, **kwargs):
        # Delete the media file
        default_storage.delete(self.image.name)
        super().delete(*args, **kwargs)

# Create your models here.
class Faq(models.Model):
    question = models.TextField()
    answer = models.TextField()