from django.db import migrations


def create_search_index(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
        # Match Django's PostgreSQL icontains expression for all three OR branches.
        schema_editor.execute("""
            CREATE INDEX CONCURRENTLY lead_search_trgm ON leads_lead USING gin (
                UPPER(name::text) gin_trgm_ops,
                UPPER(company::text) gin_trgm_ops,
                UPPER(email::text) gin_trgm_ops
            )
        """)


def drop_search_index(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        # Other applications may already use the extension.
        schema_editor.execute("DROP INDEX CONCURRENTLY lead_search_trgm")


class Migration(migrations.Migration):
    atomic = False
    dependencies = [("leads", "0002_initial")]
    operations = [migrations.RunPython(create_search_index, drop_search_index)]
