Change Log
----------

..
   All enhancements and patches to completion_aggregator will be documented
   in this file.  It adheres to the structure of http://keepachangelog.com/ ,
   but in reStructuredText instead of Markdown (for ease of incorporation into
   Sphinx documentation and the PyPI description).

   This project adheres to Semantic Versioning (http://semver.org/).

.. There should always be an "Unreleased" section for changes pending release.

Unreleased
~~~~~~~~~~

[4.6.0] - 2026-12-07
~~~~~~~~~~~~~~~~~~~~

* Add ``COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS_EXCLUDED_COURSES`` setting
  to skip the course-wide reaggregation triggered by the ``course_published``
  and ``item_deleted`` signals for selected courses.
* Rename the ``ENABLE_COURSE_ACTIVITY_SIGNALS`` setting to
  ``COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS``. The old name is still
  supported for backward compatibility.

[4.5.1] - 2026-12-07
~~~~~~~~~~~~~~~~~~~~

* Fix aggregators that were left with outdated values when stale completions
  were processed out of chronological order. Aggregators are now also updated
  when their recalculated values differ from the stored ones.
* Fix ``perform_aggregation`` skipping the oldest StaleCompletions when the
  number of pending StaleCompletions exceeded the batch size.

[4.5.0] - 2026-05-19
~~~~~~~~~~~~~~~~~~~~

* Add ``COMPLETION_AGGREGATOR_UPDATER_CACHE_TIMEOUT`` setting to configure the
  per-user UpdaterCache timeout. Default remains 600 seconds (10 minutes) for
  backward compatibility.
* Add ``COMPLETION_AGGREGATOR_USE_COLLECTED_BLOCK_STRUCTURE`` setting to enable
  use of the platform's pre-cached BlockStructure (24-hour TTL) instead of
  rebuilding it on every UpdaterCache miss. Default is ``False`` for backward
  compatibility. Set to ``True`` in production for reduced CPU usage.

[4.4.1] - 2026-05-11
~~~~~~~~~~~~~~~~~~~~

* Add ``username`` in events data.

[4.4.0] - 2026-01-28
~~~~~~~~~~~~~~~~~~~~

* Count XBlocks with `optional_completion`.

[4.3.0] - 2026-01-28
~~~~~~~~~~~~~~~~~~~~

* Drop support for Python 2, Python 3.8, and Django 3.2.
* Add support for Python 3.11 + 3.12 and Django 4.2 + 5.2.
* Fix the ``stats`` API endpoint.
* Fix the ``ENROLLMENT_TRACK_UPDATED`` signal.
* Remove unused compat imports.

[4.2.0] - 2024-06-21
~~~~~~~~~~~~~~~~~~~~

* Transform `openedx.completion_aggregator.progress.*` tracking log events into xAPI using edx-event-routing-backends so
  they can be included in Aspects analytics data.

[4.1.0] - 2024-06-18
~~~~~~~~~~~~~~~~~~~~

* Emit `openedx.completion_aggregator.progress.*` tracking log events for the
  various block/course types

[4.0.3] - 2023-10-24
~~~~~~~~~~~~~~~~~~~~

* Replace `xblockutils.*` imports with `xblock.utils.*`. The old imports are
  used as a fallback for compatibility with older releases.
* Remove `xblockutils` dependency.

[4.0.2] - 2023-03-03
~~~~~~~~~~~~~~~~~~~~

* Update GitHub workflows.
* Update requirements to logically organize them and allow scheduled
  requirements updates.
* Add base requirements to `setup.py`.

[4.0.1] - 2022-07-13
~~~~~~~~~~~~~~~~~~~~

* Add `COMPLETION_AGGREGATOR_AGGREGATE_UNRELEASED_BLOCKS` setting, which
  enables the use of course blocks with a release date set to a future date in
  the course completion calculation.

[4.0.0] - 2022-06-17
~~~~~~~~~~~~~~~~~~~~

* Add Maple support.
* Drop support for Python 2.
* Drop support for Django 2.X.
* Replace Travis CI with GitHub Actions.
* Fix docs quality checks.
* Fix pylint quality checks.
* Fix the build & release pipeline.

[3.2.0] - 2021-11-26
~~~~~~~~~~~~~~~~~~~~

* Add Lilac support.

[3.1.0] - 2021-04-28
~~~~~~~~~~~~~~~~~~~~

* Add Koa support.
* Upgrade Python to 3.8.

[2.2.1] - 2020-06-05
~~~~~~~~~~~~~~~~~~~~

* Fix handling of invalid keys.

[2.1.3] - 2020-05-08
~~~~~~~~~~~~~~~~~~~~

* Fix `all` option in `reaggregate_course`.

[2.1.1] - 2020-04-20
~~~~~~~~~~~~~~~~~~~~

* Pass `user.username` to Celery task instead of `user`.
* Convert `course_key` string to `CourseKey` in `reaggregate_course`.

[2.1.0] - 2020-04-17
~~~~~~~~~~~~~~~~~~~~

* Add locking mechanism to batch operations.
* Replace `course_key` with `course` in `reaggregate_course` management command.

[2.0.1] - 2020-04-17
~~~~~~~~~~~~~~~~~~~~

* Convert `course_key` to string before sending it to Celery task.

[1.0.0] - 2018-01-04
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* First release on PyPI.
* On-demand asynchronous aggregation of xblock completion.
* Provides an API to retrieve aggregations for one or many users, for one or
  many courses.
