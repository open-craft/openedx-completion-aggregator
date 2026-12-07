"""
These settings are here to use during tests, because django requires them.

In a real-world use case, apps in this project are installed into other
Django applications, so these settings will not be used.
"""

from __future__ import absolute_import, unicode_literals

from os import environ
from os.path import abspath, dirname, join


def root(*args):
    """
    Get the absolute path of the given path relative to the project root.
    """
    return join(abspath(dirname(__file__)), *args)


AUTH_USER_MODEL = 'auth.User'
CELERY_ALWAYS_EAGER = True
COMPLETION_AGGREGATOR_ASYNC_AGGREGATION = False
COMPLETION_AGGREGATOR_BLOCK_TYPES = {'course', 'chapter', 'sequential', 'vertical'}
COMPLETION_AGGREGATOR_TRACKING_EVENT_TYPES = COMPLETION_AGGREGATOR_BLOCK_TYPES
COMPLETION_AGGREGATOR_AGGREGATION_LOCK = 'COMPLETION_AGGREGATOR_AGGREGATION_LOCK'
COMPLETION_AGGREGATOR_CLEANUP_LOCK = 'COMPLETION_AGGREGATOR_CLEANUP_LOCK'
COMPLETION_AGGREGATOR_AGGREGATION_LOCK_TIMEOUT_SECONDS = 1800
COMPLETION_AGGREGATOR_CLEANUP_LOCK_TIMEOUT_SECONDS = 900
COMPLETION_AGGREGATOR_AGGREGATE_UNRELEASED_BLOCKS = False
COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS = False
COMPLETION_AGGREGATOR_COURSE_ACTIVITY_SIGNALS_EXCLUDED_COURSES = []

# Performance tuning settings (defaults for backward compatibility)
COMPLETION_AGGREGATOR_UPDATER_CACHE_TIMEOUT = 600  # 10 minutes
COMPLETION_AGGREGATOR_USE_COLLECTED_BLOCK_STRUCTURE = False

DATABASES = {
    'default': {
        'ATOMIC_REQUESTS': True,
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'completion_aggregator_test',
        'HOST': environ.get('EDXAGG_MYSQL_HOST', '127.0.0.1'),
        'PORT': int(environ.get('EDXAGG_MYSQL_PORT', 3307)),
        'USER': environ.get('EDXAGG_MYSQL_USER', 'root'),
        'PASSWORD': environ.get('EDXAGG_MYSQL_PASSWORD', 'rootpw'),
        'OPTIONS': {
            'init_command': "SET sql_mode='ALLOW_INVALID_DATES'",
        }
    }
}
DEBUG = True
INSTALLED_APPS = (
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'django.contrib.messages',
    'django.contrib.sessions',
    'django.contrib.admin',
    'completion',
    'oauth2_provider',
    'waffle',
    'test_utils.test_app',
    'eventtracking.django.apps.EventTrackingConfig',
    'event_routing_backends',
    'completion_aggregator',
)

LOCALE_PATHS = [root('completion_aggregator', 'conf', 'locale')]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

REST_FRAMEWORK = {
    'PAGE_SIZE': 10,
}

ROOT_URLCONF = 'completion_aggregator.urls'
SECRET_KEY = 'insecure-secret-key'
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.contrib.auth.context_processors.auth',  # this is required for admin
                'django.contrib.messages.context_processors.messages',  # this is required for admin
                'django.template.context_processors.request',  # this is required for admin
            ],
        },
    },
]
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'

# Suppress noisy import errors from event_routing_backends when running outside LMS.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'loggers': {
        'event_routing_backends.helpers': {
            'level': 'CRITICAL',
        },
    },
}

# Enables event tracking in the tests, see https://github.com/openedx/event-tracking
EVENT_TRACKING_ENABLED = True
EVENT_TRACKING_BACKENDS = {}
# Provided so the generated xAPI events use a known LMS URL when testing.
LMS_ROOT_URL = "http://localhost:18000"
# Provided so the generated xAPI events use a known "event routing backends package string" when testing.
RUNNING_WITH_TEST_SETTINGS = True

# pylint: disable=unused-import,wrong-import-position
from test_utils.test_app import celery  # isort:skip
