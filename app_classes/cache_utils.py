import hashlib
from types import SimpleNamespace

from django.core.cache import cache


CACHE_TIMEOUT = 60 * 15


def cache_version(namespace):
    return cache.get(f"cache-version:{namespace}", 1)


def bump_cache_version(namespace):
    key = f"cache-version:{namespace}"
    cache.set(key, cache.get(key, 1) + 1, None)


def versioned_key(namespace, *parts):
    version = cache_version(namespace)
    suffix = ":".join(str(part) for part in parts)
    return f"{namespace}:v{version}:{suffix}" if suffix else f"{namespace}:v{version}"


def query_hash(request):
    querystring = request.META.get("QUERY_STRING", "")
    return hashlib.md5(querystring.encode("utf-8")).hexdigest()


def activity_snapshot(activity):
    return {
        "id": activity.id,
        "slug": activity.slug,
        "title": activity.title,
        "description": activity.description,
        "year": activity.year,
        "semester": activity.semester,
        "activity_type": activity.activity_type,
        "language": activity.language,
        "date": activity.date,
        "start_time": activity.start_time,
        "end_time": activity.end_time,
        "duration": activity.duration,
        "venue": activity.venue,
        "capacity": activity.capacity,
        "price": activity.price,
        "speakers": [
            {
                "speaker": {
                    "name": link.speaker.name,
                    "position": link.speaker.position,
                    "company": link.speaker.company,
                }
            }
            for link in activity.speakers.all()
        ],
    }


def student_snapshot(student):
    return {
        "id_number": student.id_number,
        "username": student.username,
        "email": student.email,
        "given_name": student.given_name,
        "surname": student.surname,
        "middle_initial": student.middle_initial,
        "suffix": student.suffix,
        "year": student.year,
        "course": student.course,
        "is_volunteer": student.volunteered_activities.exists(),
        "batch": batch_snapshot(student.batch),
    }


def batch_snapshot(batch):
    if batch is None:
        return None
    return {
        "id": batch.id,
        "batch_number": batch.batch_number,
        "year": batch.year,
        "semester": batch.semester,
        "start_date": batch.start_date,
        "end_date": batch.end_date,
        "allowed": batch.allowed,
        "is_full": batch.is_full,
        "is_ffa": batch.is_ffa,
        "is_current": batch.is_current,
    }


class SnapshotCollection(list):
    def all(self):
        return self


def activity_from_snapshot(snapshot):
    activity = SimpleNamespace(**snapshot)
    activity.speakers = SnapshotCollection(
        SimpleNamespace(speaker=SimpleNamespace(**speaker['speaker']))
        for speaker in snapshot['speakers']
    )
    return activity