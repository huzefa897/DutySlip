from django.db import migrations, models
import django.db.models.deletion


def snapshot_key():
    return models.ForeignKey(
        blank=True,
        null=True,
        on_delete=django.db.models.deletion.PROTECT,
        related_name="+",
        to="api.businesssnapshot",
    )


def text(length):
    return models.CharField(blank=True, max_length=length)


class Migration(migrations.Migration):
    dependencies = [("api", "0017_invoice_numbers")]

    operations = [
        migrations.CreateModel(
            name="BusinessSnapshot",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=255)),
                ("abn", models.CharField(max_length=50)),
                ("address", models.TextField()),
                ("phone", models.CharField(max_length=50)),
                ("email", models.EmailField(max_length=254)),
                ("logo", models.TextField(blank=True, null=True)),
                ("currency", models.CharField(default="USD", max_length=5)),
            ],
        ),
        migrations.AddField("invoice", "business", snapshot_key()),
        migrations.AddField("invoice", "company_name", text(255)),
        migrations.AddField("invoice", "company_abn", text(50)),
        migrations.AddField("dutyslip", "business", snapshot_key()),
        migrations.AddField("dutyslip", "company_name", text(255)),
        migrations.AddField("dutyslip", "car_name", text(100)),
    ]
