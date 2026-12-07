"""
Handlers for signals emitted by block completion models.
"""
from __future__ import absolute_import, division, print_function, unicode_literals

import logging

from django.conf import settings
from django.db.models.signals import post_save

from . import batch, compat, models
from .tasks import handler_tasks

log = logging.getLogger(__name__)


def register():
    """
    Register signal handlers.
    """
    post_save.connect(completion_updated_handler, sender=compat.get_aggregated_model())

    if not _course_activity_signals_enabled():
        return
    try:
        from xmodule.modulestore.django import SignalHandler
    except ImportError:
        log.warning(
            "Could not import modulestore signal handlers. Completion Aggregator not hooked up to edx-platform."
        )
    else:
        SignalHandler.course_published.connect(course_published_handler)
        SignalHandler.item_deleted.connect(item_deleted_handler)

    ginkgo_error_template = "%s signal not found. If this is a solutions/ginkgo server, this is expected."

    try:
        from openedx.core.djangoapps.course_groups.signals.signals import COHORT_MEMBERSHIP_UPDATED
    except ImportError:
        log.info(ginkgo_error_template, "COHORT_MEMBERSHIP_UPDATED")
    else:
        COHORT_MEMBERSHIP_UPDATED.connect(cohort_updated_handler)

    try:
        from common.djangoapps.student.signals import ENROLLMENT_TRACK_UPDATED
    except ImportError:
        log.info(ginkgo_error_template, "ENROLLMENT_TRACK_UPDATED")
    else:
        ENROLLMENT_TRACK_UPDATED.connect(cohort_updated_handler)


def _course_activity_signals_enabled():
    """
    Return True if aggregators should be updated after course changes.

    `ENABLE_COURSE_ACTIVITY_SIGNALS` is the legacy name of this setting, kept for backward compatibility.
    """
    return any(
        getattr(settings, setting_name, False)
        for setting_name in ('COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS', 'ENABLE_COURSE_ACTIVITY_SIGNALS')
    )


# Signal handlers frequently ignore arguments passed to them.  No need to lint them.
# pylint: disable=unused-argument


def _is_excluded_from_course_activity_signals(course_str, signal_name):
    """
    Return True if course-wide reaggregation is disabled for the course.

    Course-wide reaggregation marks all users with Aggregators in the course as stale, which is too
    expensive for courses with a very large number of learners.
    """
    excluded_courses = getattr(settings, 'COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS_EXCLUDED_COURSES', None)
    if excluded_courses and course_str in {str(course) for course in excluded_courses}:
        log.info("Skipping reaggregation of excluded course %s on %s signal", course_str, signal_name)
        return True
    return False


def item_deleted_handler(usage_key, user_id, **kwargs):
    """
    Update aggregators when an item change happens.

    We cannot pass the usage key to the update_aggregators task, because the
    block is no longer part of the course graph, so we would be unable to find
    its parent blocks.
    """
    # Ordinarily we have to worry about losing course run information when
    # extracting a course_key from a usage_key, but the item_delete signal is
    # only fired from split-mongo, so it will always contain the course run.
    course_str = str(usage_key.course_key)
    if _is_excluded_from_course_activity_signals(course_str, 'item_deleted'):
        return

    log.debug("Updating aggregators due to item_deleted signal")
    handler_tasks.mark_all_stale.delay(course_key=course_str)


def course_published_handler(course_key, **kwargs):
    """
    Update aggregators when a general course change happens.
    """
    course_str = str(course_key)
    if _is_excluded_from_course_activity_signals(course_str, 'course_published'):
        return

    log.debug("Updating aggregators due to course_published signal")
    handler_tasks.mark_all_stale.delay(course_key=course_str)


def cohort_updated_handler(user, course_key, **kwargs):
    """
    Update aggregators for a user when the user changes cohort or enrollment track.
    """
    log.debug("Updating aggregators due to cohort or enrollment update signal")
    course_str = str(course_key)
    handler_tasks.mark_all_stale.delay(course_key=course_str, users=[user.username])


def completion_updated_handler(signal, sender, instance, created, raw, using, update_fields, **kwargs):
    """
    Update aggregate completions based on a changed block.
    """
    if raw:  # pragma: no cover
        # Raw saves are performed when loading fixtures, and should not cause
        # cascading updates.  This is excluded from coverage, because the only
        # method django provides for loading fixtures is via a management
        # command.
        return

    log.debug(
        "Updating aggregators for %s in %s.  Updated block: %s",
        instance.user.username,
        instance.context_key,
        instance.block_key,
    )
    models.StaleCompletion.objects.create(
        username=instance.user.username,
        course_key=instance.context_key,
        block_key=instance.block_key
    )
    if not getattr(settings, 'COMPLETION_AGGREGATOR_ASYNC_AGGREGATION', False):
        batch.perform_aggregation()
        batch.perform_cleanup()
