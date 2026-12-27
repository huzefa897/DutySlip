from django.db import migrations, models


def keep_issued_numbers(apps, schema_editor):
    """Invoices already issued keep the number they showed."""
    invoices = apps.get_model("api", "Invoice").objects.all()
    for invoice in invoices:
        invoice.serial = invoice.id
        invoice.number = f"786/110/{invoice.created_at.year}{invoice.id:03}"
    invoices.model.objects.bulk_update(invoices, ["serial", "number"])


class Migration(migrations.Migration):
    dependencies = [("api", "0016_rename_amount_total_company_rate")]

    operations = [
        migrations.AddField(
            model_name="businesssettings",
            name="invoice_prefix",
            field=models.CharField(blank=True, default="ST/786/", max_length=20),
        ),
        migrations.AddField(
            model_name="invoice",
            name="serial",
            field=models.PositiveIntegerField(editable=False, null=True),
        ),
        migrations.AddField(
            model_name="invoice",
            name="number",
            field=models.CharField(default="", editable=False, max_length=40),
            preserve_default=False,
        ),
        migrations.RunPython(keep_issued_numbers, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="invoice",
            name="serial",
            field=models.PositiveIntegerField(editable=False, unique=True),
        ),
    ]
