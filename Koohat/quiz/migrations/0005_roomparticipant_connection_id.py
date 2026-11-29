from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("quiz", "0004_quizroom_roomparticipant_playeranswer_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="roomparticipant",
            name="connection_id",
            field=models.CharField(blank=True, default="", max_length=255),
        ),
    ]
