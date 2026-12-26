import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("api", "0015_rename_trip_to_duty_slip")]

    operations = [
        migrations.RenameModel(old_name="CompanyCarRate", new_name="CompanyRate"),
        migrations.RenameField("dutyslip", "row_total", "amount"),
        migrations.RenameField("invoice", "grand_total", "total"),
        migrations.AlterField(
            model_name="companyrate",
            name="company",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="company_rates",
                to="api.company",
            ),
        ),
    ]
