from datetime import datetime, timedelta

from django.db import models
from django.contrib.auth.models import User, AbstractUser
from django.conf import settings

from app_batching.models import Batch

import uuid
"""
# This model file for classes handles models responsible for the activities and attendances.
# Models: Speaker, Activity
# Associative models: ActivityToSpeaker, ActivityToBatch, Attendance, AttendanceCollector, AttendanceCollection
"""

ACTIVITY_TYPES = [
    ('Talk/Panel', 'Talk/Panel'),
    ('Performance', 'Performance'),
    ('Workshop', 'Workshop'),
    ('Film showing', 'Film showing'),
    ('Trip', 'Trip'),
    ('Other', 'Other'),
]

LANGUAGE_TYPES = [
    ('Taglish', 'Taglish'),
    ('English', 'English'),
    ('Filipino', 'Filipino')
]


VOLUNTEER_TYPES = [
    ('Core Team', 'Core Team'),
    ('Documentations', 'Documentations'),
    ('Developer', 'Developer'),
    ('Activity Organizer', ' Activity Organizer'),
    ('Attendance Collector', 'Attendance Collector'),
    ('Event Ops', 'Event Ops'),
    ('Student', 'Student'),
    ('Other', 'Other')
]

class Speaker(models.Model):
    """
    # This class is responsible for modelling the speaker object.
    # This defines the information about the speaker for an activity.
    """
    name = models.CharField(max_length=255)
    position = models.CharField(max_length=255, null=True, blank=True)
    company = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.name
    
    def __repr__(self):
        return self.name
    
class Activity(models.Model):
    """
    # This class is responsible for modelling the activity entry object.
    # This defines the information about the activity and their timeslot.
    """
    slug = models.SlugField(unique=True, default=uuid.uuid4, null=True)
    title = models.TextField()
    description = models.TextField()
    year = models.IntegerField()
    semester = models.IntegerField()
    activity_type = models.CharField(choices=ACTIVITY_TYPES, max_length=21, default="Other", db_index=True)
    language = models.CharField(choices=LANGUAGE_TYPES, max_length=15, default="Taglish")
    date = models.DateField(db_index=True)
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration = models.DurationField(null=True, blank=True)
    venue = models.CharField(max_length=255)
    capacity = models.IntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return "{} | {} ({}) | {}".format(self.slug, self.title, self.activity_type, self.venue)
    
    def __repr__(self):
        return "{} | {} ({}) | {}".format(self.slug, self.title, self.activity_type, self.venue)
    
    def save(self, *args, **kwargs):
        start_delta = timedelta(hours=self.start_time.hour, minutes=self.start_time.minute)
        end_delta = timedelta(hours=self.end_time.hour, minutes=self.end_time.minute)
        self.duration = end_delta - start_delta
        super(Activity, self).save(*args, **kwargs)

    def remaining_slots(self):
        batch = Batch.objects.get(allowed=True)
        return ActivityToBatch.objects.get(activity=self, batch=batch).remaining_slots

    def is_conflict_with_activity(self, activity):
        if (self.date != activity.date) \
        or (self.start_time >= activity.end_time and activity.start_time >= self.end_time and activity.start_time <= activity.end_time) \
        or (self.start_time <= self.end_time and activity.start_time >= self.end_time and activity.start_time <= activity.end_time) \
        or (self.start_time <= self.end_time and self.start_time >= activity.end_time and activity.start_time <= activity.end_time) \
        or (self.start_time <= self.end_time and self.start_time >= activity.end_time and activity.start_time >= self.end_time):
            return False
        return True

    class Meta:
        ordering = ['slug','date', 'start_time', 'end_time', 'title', 'activity_type']
        verbose_name_plural = "Activities"
class Student(AbstractUser):
    """
    # This class is responsible for modelling the student object. This model is linked to the User model.
    # Information about the student is defined here.
    """
    id_number = models.IntegerField(unique=True, primary_key=True)
    email = models.EmailField(max_length=255, db_index=True)
    given_name = models.CharField(max_length=255)
    surname = models.CharField(max_length=255)
    middle_initial = models.CharField(max_length=7, null=True, blank=True)
    suffix = models.CharField(max_length=7, null=True, blank=True)
    year = models.IntegerField(default=0)
    course = models.CharField(max_length=31)

    # Batching
    batch = models.ForeignKey('app_batching.Batch', on_delete=models.SET_NULL, null=True, blank=True, related_name='students')

    
    def __str__(self):
        return "{} ({}, {})".format(self.id_number, self.surname, self.given_name)
    
    def __repr__(self):
        return "{} ({}, {})".format(self.id_number, self.surname, self.given_name)

    @property
    def full_name_surname(self):
        return "{}, {} {} {}".format(self.surname, self.given_name, self.suffix if self.suffix else "", self.middle_initial if self.middle_initial else "")

    @property
    def full_name_given(self):
        return "{} {} {} {}".format(self.given_name, self.middle_initial if self.middle_initial else "", self.surname, self.suffix if self.suffix else "")

    @property
    def is_volunteer(self):
        return self.volunteered_activities.exists() 

    @property
    def is_attendance_volunteer(self):
        return self.volunteered_activities.all().filter(role__in=['Attendance Collector']).exists()

    @property
    def role(self):
        return self.volunteered_activities.first().role if self.is_volunteer else None

    class Meta:
        ordering = ['id_number', 'surname']
    
class ActivityToSpeaker(models.Model):
    """
    # This class is responsible for modelling the relationship between Speaker and Activity models.
    # This defines which speaker is assigned to which activity.
    """
    activity = models.ForeignKey('Activity', on_delete=models.CASCADE, related_name='speakers')
    speaker = models.ForeignKey('Speaker', on_delete=models.CASCADE, related_name='activities')
    
    def __str__(self):
        return "{} by {}".format(self.activity.title, self.speaker)
    
    def __repr__(self):
        return "{} by {}".format(self.activity.title, self.speaker)
    class Meta:
        verbose_name_plural = "Activity to Speakers"
    

class ActivityToBatch(models.Model):
    """
    # This class is responsible for modelling the relationship between Batch and Activity models.
    # This defines which activities are available for enlistment for that certain batch.
    # This also handles the enlistment/delistment process by creating attendance records.
    """
    activity = models.ForeignKey('Activity', on_delete=models.CASCADE, related_name='batches')
    batch = models.ForeignKey('app_batching.Batch', on_delete=models.CASCADE, related_name='activities')
    total_slots = models.IntegerField()
    remaining_slots = models.IntegerField()

    def decrement_slots(self, *args, **kwargs):
        if self.remaining_slots > 0:
            self.remaining_slots -= 1
        super(Batch, self).save(*args, **kwargs)
    
    def enlist_student(self, student):
        if self.batch.is_ffa or self.batch.allowed:
            if self.remaining_slots > 0:
                self.remaining_slots -= 1
                Attendance.objects.create(student=student, activity=self.activity, time_enlisted=datetime.now())
                self.save()
            else:
                raise Exception("Activity is full.")
        else:
            raise Exception("Student is not allowed to enlist in this batch.")

    def delist_student(self, student):
        if self.batch.is_ffa or self.batch.allowed:
            try:
                Attendance.objects.get(student=student, activity=self.activity).delete()
                self.remaining_slots += 1
                self.remaining_slots = min(self.remaining_slots, self.total_slots)
                self.save()
            except:
                raise Exception("Enlistment not found. Cannot delist from the enlistment.")
        else:
            raise Exception("Student is not allowed to delist in this batch.")
        
    def __str__(self):
        return "[Batch {}] {}".format(self.batch.batch_number, self.activity.title)

    def __repr__(self):
        return "[Batch {}] {}".format(self.batch.batch_number, self.activity.title)

    class Meta:
        verbose_name_plural = "Activity to Batches"
        

class Attendance(models.Model):
    """
    # This class is responsible for modelling the relationship between Student and Activity models.
    # This defines which activities have the student enlisted on, and track their attendance.
    """
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='activities')
    activity = models.ForeignKey('Activity', on_delete=models.CASCADE, related_name='attendees', null=True)
    time_enlisted = models.DateTimeField(null=True, blank=True, db_index=True)
    time_attended = models.DateTimeField(null=True, blank=True, db_index=True)
    
    def __str__(self):
        return "{} -- {}".format(self.student.id_number, self.activity)
    
    def __repr__(self):
        return "{} -- {}".format(self.student.id_number, self.activity)

    class Meta:
        ordering = ['student__surname', 'student__id_number']


class AttendanceCollection(models.Model):
    """
    # This class is responsible for modelling the relationship between AttendanceCollector and Attendance models.
    # This defines which collector collected a certain attendance and the attendance of this collection.
    """
    collector = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='attended_activities')
    attendance = models.ForeignKey('Attendance', on_delete=models.CASCADE, related_name='collectors')
    time_collected = models.DateTimeField(null=True, blank=True)
    is_walkin = models.BooleanField(default=False)
    is_attended = models.BooleanField()
    
    def __str__(self):
        return "[{}] {}".format(self.collector.id_number, self.attendance)
    
    def __repr__(self):
        return "[{}] {}".format(self.collector.id_number, self.attendance)

    
class Required(models.Model):
    """
    # This class is responsible for modelling the relationship between Student and Requiring models.
    # This defines the assignment of the student to a certain requiring class.
    """
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='requirements')
    requiring = models.ForeignKey('app_batching.Requiring', on_delete=models.CASCADE, related_name='students')

    def __str__(self) -> str:
        return "{} -- Required in {} - {}".format(self.student.id_number, self.requiring.course, self.requiring.section)
    
    def __repr__(self) -> str:
        return "{} -- Required in {} - {}".format(self.student.id_number, self.requiring.course, self.requiring.section)
    class Meta:
        verbose_name_plural = "Required students to classes"

class Volunteer(models.Model):
    """
    # This class is responsible for modelling the volunteer hours of a student.
    # This defines the credited and attended hours of a student.
    """
    student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='volunteered_activities')
    activity = models.ForeignKey('Activity', on_delete=models.CASCADE, related_name='volunteers')
    role = models.CharField(max_length=31, choices=VOLUNTEER_TYPES, default='Attendance Collector')
    credited_hours = models.DurationField(null=True, blank=True)
    attended_hours = models.DurationField(null=True, blank=True)

    def __str__(self):
        return "{} - {}  - {} ".format(self.student.id_number, self.activity, self.role)
    
    def __repr__(self):
        return "{} - {}  - {} ".format(self.student.id_number, self.activity, self.role)