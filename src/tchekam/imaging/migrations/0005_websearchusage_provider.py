from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("imaging", "0004_sighting_group_fk")]

    operations = [
        migrations.AddField(
            model_name="websearchusage",
            name="provider",
            # Every call recorded before this migration went to SerpAPI.
            field=models.CharField(default="serpapi", max_length=20),
            preserve_default=False,
        ),
    ]
