"""Runs schema.sql, so the test database is built from the same file as the real one."""
from django.conf import settings
from django.db import migrations


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.RunSQL((settings.BASE_DIR / "schema.sql").read_text()),
    ]
