from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("ai", "0004_agentrun_stt_calls")]

    operations = [
        migrations.RemoveField(model_name="agentcontrol", name="pilot_users"),
        migrations.RemoveField(model_name="agentcontrol", name="rollout_percentage"),
    ]
