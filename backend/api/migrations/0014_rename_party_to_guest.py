import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("api", "0013_dutyslip_rates")]

    operations = [
        migrations.RenameModel(old_name="Party", new_name="Guest"),
        migrations.RenameField("dutyslip", "party", "guest"),
        migrations.RenameField("dutyslip", "party_name", "guest_name"),
        migrations.RenameField("invoice", "party", "guest"),
        migrations.RenameField("invoice", "party_name", "guest_name"),
        migrations.AlterField(
            model_name="guest",
            name="company",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="guests",
                to="api.company",
            ),
        ),
    ]
