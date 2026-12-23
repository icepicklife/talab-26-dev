from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from app_batching.models import Batch
from app_classes.cache_utils import bump_cache_version
from app_classes.models import Activity, ActivityToBatch, ActivityToSpeaker, Attendance, Speaker, Student, Volunteer


@receiver([post_save, post_delete], sender=Activity)
@receiver([post_save, post_delete], sender=Speaker)
@receiver([post_save, post_delete], sender=ActivityToSpeaker)
@receiver([post_save, post_delete], sender=ActivityToBatch)
def invalidate_activity_cache(**kwargs):
    bump_cache_version("activities")


@receiver([post_save, post_delete], sender=Batch)
def invalidate_batch_cache(**kwargs):
    bump_cache_version("batches")
    bump_cache_version("students")


@receiver([post_save, post_delete], sender=Student)
def invalidate_student_cache(instance, **kwargs):
    bump_cache_version("students")
    bump_cache_version("batches")


@receiver([post_save, post_delete], sender=Attendance)
@receiver([post_save, post_delete], sender=Volunteer)
def invalidate_student_activity_cache(instance, **kwargs):
    bump_cache_version("students")