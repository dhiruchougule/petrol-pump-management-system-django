"""
Test runner for a project whose tables already exist (managed = False).

For the test run only:
  * unmanaged models are switched to managed so Django builds them in the
    temporary test database, and
  * migrations are skipped (tables are created straight from the models).
Your real database is never touched by tests.
"""
from django.apps import apps
from django.conf import settings
from django.test.runner import DiscoverRunner


class _NoMigrations(dict):
    def __contains__(self, item):
        return True

    def __getitem__(self, item):
        return None


class UnmanagedModelTestRunner(DiscoverRunner):
    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        self._unmanaged = [m for m in apps.get_models() if not m._meta.managed]
        for m in self._unmanaged:
            m._meta.managed = True
        settings.MIGRATION_MODULES = _NoMigrations()

    def teardown_test_environment(self, **kwargs):
        for m in self._unmanaged:
            m._meta.managed = False
        super().teardown_test_environment(**kwargs)
