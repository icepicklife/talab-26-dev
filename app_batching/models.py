from django.db import models
from django.contrib.auth.models import User, AbstractUser
from django.conf import settings

# Create your models here.

"""
# This model file for batching handles models responsible for the batching implementations.
# Models: Batch, Requiring
"""

class Batch(models.Model):
    """
    # This class is responsible for modelling the batch object.
    # This defines the behavior of enlistment and which batch is active.
    """
    batch_number = models.IntegerField(unique=True)
    year = models.IntegerField()
    semester = models.IntegerField()
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    allowed = models.BooleanField(default=False)
    is_full = models.BooleanField(default=False)
    is_ffa = models.BooleanField(default=False)
    is_current = models.BooleanField(default=False)


    def set_as_current(self):
        Batch.objects.filter(is_current=True).update(is_current=False)
        self.is_current = True
        self.save()
        
    def __str__(self):
        return "Batch {} ({}-{}) {}".format(self.batch_number, self.year, self.semester, "ALLOWED" if self.allowed else "NOT ALLOWED")
    
    def __repr__(self):
        return "Batch {} ({}-{}) {}".format(self.batch_number, self.year, self.semester, "ALLOWED" if self.allowed else "NOT ALLOWED")
    class Meta:
        verbose_name_plural = "Batches"
    

class Requiring(models.Model):
    """
    # This class is responsible for modelling the requiring model.
    # This defines which courses requires TALAB, and is needed for report generation.
    """
    year = models.IntegerField()
    sem = models.IntegerField()
    course = models.CharField(max_length=255)
    section = models.CharField(max_length=255)
    teacher = models.CharField(max_length=255)

    def __str__(self):
        return "({}-{}) {} - {}".format(self.year, self.sem, self.course, self.section)
    
    def __repr__(self):
        return "({}-{}) {} - {}".format(self.year, self.sem, self.course, self.section)
    class Meta:
        verbose_name_plural = "Requiring classes"
