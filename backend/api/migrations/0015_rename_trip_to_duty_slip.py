import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("api", "0014_rename_party_to_guest")]

    operations = [
        migrations.RenameField("dutyslip", "trip_type", "duty_type"),
        migrations.RenameField("invoice", "invoice_type", "duty_type"),
        migrations.AlterField(
            model_name="dutyslip",
            name="company",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="duty_slips",
                to="api.company",
            ),
        ),
        migrations.AlterField(
            model_name="dutyslip",
            name="guest",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="duty_slips",
                to="api.guest",
            ),
        ),
        migrations.AlterField(
            model_name="dutyslip",
            name="invoice",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="duty_slips",
                to="api.invoice",
            ),
        ),
    ]
