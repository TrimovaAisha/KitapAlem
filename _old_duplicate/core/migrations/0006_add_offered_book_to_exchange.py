from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0005_alter_directmessage_options"),
    ]

    operations = [
        migrations.AddField(
            model_name="exchange",
            name="offered_book",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="offered_in_exchanges",
                to="core.book",
            ),
        ),
    ]
