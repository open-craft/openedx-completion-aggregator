"""
Common settings for completion_aggregator.
"""

from __future__ import absolute_import, division, print_function, unicode_literals

from event_routing_backends.utils.settings import event_tracking_backends_config


def plugin_settings(settings):
    """
    Modify the provided settings object with settings specific to this plugin.
    """
    settings.COMPLETION_AGGREGATOR_BLOCK_TYPES = {
        'course',
        'chapter',
        'sequential',
        'vertical',
    }

    # Emit feature publishes progress events to track aggregated completion.
    # Defaults to the full set of block types subject to completion aggregation.
    # Block types may be removed from this list to limit the tracking log events emitted.
    settings.COMPLETION_AGGREGATOR_TRACKING_EVENT_TYPES = settings.COMPLETION_AGGREGATOR_BLOCK_TYPES.copy()

    # Synchronous completion aggregation is enabled by default
    settings.COMPLETION_AGGREGATOR_ASYNC_AGGREGATION = False

    # Names of the batch operations locks
    settings.COMPLETION_AGGREGATOR_AGGREGATION_LOCK = 'COMPLETION_AGGREGATOR_AGGREGATION_LOCK'
    settings.COMPLETION_AGGREGATOR_CLEANUP_LOCK = 'COMPLETION_AGGREGATOR_CLEANUP_LOCK'

    # Define how long should the locks be kept. They are released after completing the operation, so there are two
    # possible scenarios for releasing the lock on timeout:
    # 1. The management command takes more than 1800s - in this case you should set a higher limit for the lock.
    # 2. The management command didn't exit successfully. You should check the logs to find out why.
    settings.COMPLETION_AGGREGATOR_AGGREGATION_LOCK_TIMEOUT_SECONDS = 1800
    settings.COMPLETION_AGGREGATOR_CLEANUP_LOCK_TIMEOUT_SECONDS = 900

    # Enables the use of course blocks with a release date set to a future date in the course completion calculation.
    # By default, unreleased blocks are excluded from the aggregation, and course is considered 100% completed if all
    # user-viewable blocks are completed.
    # Notes:
    # 1. All courses should be reaggregated for the changes to take effect.
    # 2. It's not possible to revert this change by reaggregation without manually removing existing Aggregators.
    settings.COMPLETION_AGGREGATOR_AGGREGATE_UNRELEASED_BLOCKS = False

    # Update aggregators after course changes (`course_published` and `item_deleted` signals), and after a user's cohort
    # or enrollment track changes. `ENABLE_COURSE_ACTIVITY_SIGNALS` is the legacy name of this setting, which is still
    # supported for backward compatibility. Enabling either of them enables this feature.
    settings.COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS = False

    # Course keys (e.g. "course-v1:Org+Course+Run") for which the course-wide reaggregation triggered by the
    # `course_published` and `item_deleted` signals is skipped. It only matters when
    # `COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS` is enabled. Each of these signals marks all users with Aggregators
    # in the course as stale, which is too expensive for courses with a very large number of learners. Aggregators in
    # excluded courses are not updated after course changes; use the `reaggregate_course` management command to refresh
    # them when needed.
    settings.COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS_EXCLUDED_COURSES = []

    # -------------------------------------------------------------------------
    # Performance tuning settings
    # -------------------------------------------------------------------------

    # Timeout in seconds for the per-user UpdaterCache.
    # This cache stores the simplified course block structure for a user to avoid
    # repeatedly calling the expensive course_blocks API during a session.
    # Default: 600 seconds (10 minutes)
    # Increasing this value reduces CPU usage but may delay visibility of course
    # structure changes to users. The platform's BlockStructure cache (24-hour TTL)
    # handles course publish updates, so this can safely be increased.
    settings.COMPLETION_AGGREGATOR_UPDATER_CACHE_TIMEOUT = 600

    # When enabled, the aggregator will attempt to use the platform's pre-cached
    # BlockStructure (typically cached for 24 hours) instead of rebuilding it from
    # scratch. This significantly reduces CPU usage when the UpdaterCache expires.
    # The platform automatically updates this cache when courses are published via
    # the course_published signal.
    # Default: False (for backward compatibility)
    # Set to True in production for better performance.
    settings.COMPLETION_AGGREGATOR_USE_COLLECTED_BLOCK_STRUCTURE = False

    # Whitelist the aggregator events for use with event routing backends xAPI backend.
    # If these settings don't already exist, then ERB hasn't been loaded yet, so we need to set them to empty lists.
    # But once ERB does load it will append its events to our list, preserving what we added here.
    if not hasattr(settings, 'EVENT_TRACKING_BACKENDS_ALLOWED_XAPI_EVENTS'):
        settings.EVENT_TRACKING_BACKENDS_ALLOWED_XAPI_EVENTS = []
    if not hasattr(settings, 'EVENT_TRACKING_BACKENDS_ALLOWED_CALIPER_EVENTS'):
        settings.EVENT_TRACKING_BACKENDS_ALLOWED_CALIPER_EVENTS = []
    enabled_aggregator_events = [
        f'openedx.completion_aggregator.progress.{block_type}'

        for block_type in settings.COMPLETION_AGGREGATOR_TRACKING_EVENT_TYPES
    ]
    settings.EVENT_TRACKING_BACKENDS_ALLOWED_XAPI_EVENTS += enabled_aggregator_events
    settings.EVENT_TRACKING_BACKENDS.update(event_tracking_backends_config(
        settings,
        settings.EVENT_TRACKING_BACKENDS_ALLOWED_XAPI_EVENTS,
        settings.EVENT_TRACKING_BACKENDS_ALLOWED_CALIPER_EVENTS,
    ))
