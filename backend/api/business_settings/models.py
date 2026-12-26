from django.db import models


class BusinessSettings(models.Model):
    name = models.CharField(max_length=255)
    abn = models.CharField(max_length=50)
    address = models.TextField()
    phone = models.CharField(max_length=50)
    email = models.EmailField()
    logo = models.TextField(blank=True, null=True)
    currency = models.CharField(
        max_length=5,
        choices=[("USD", "Dollar ($)"), ("INR", "Rupee (₹)")],
        default="USD",
    )
    # New invoice numbers start with this; issued ones keep what they have
    invoice_prefix = models.CharField(max_length=20, default="ST/786/", blank=True)
    # GitHub backup config
    github_token = models.CharField(max_length=255, blank=True, null=True)
    github_username = models.CharField(max_length=100, blank=True, null=True)
    github_repo = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Business Settings"
        verbose_name_plural = "Business Settings"

    def __str__(self):
        return self.name


class BusinessSnapshot(models.Model):
    """The business details as they were when a record was created.

    Identical details are stored once and shared, so the logo isn't copied onto
    every duty slip.
    """

    FIELDS = ("name", "abn", "address", "phone", "email", "logo", "currency")

    name = models.CharField(max_length=255)
    abn = models.CharField(max_length=50)
    address = models.TextField()
    phone = models.CharField(max_length=50)
    email = models.EmailField()
    logo = models.TextField(blank=True, null=True)
    currency = models.CharField(max_length=5, default="USD")

    def __str__(self):
        return self.name

    @classmethod
    def current(cls):
        """The snapshot for the business as it is now, or None before setup."""
        settings = BusinessSettings.objects.first()
        if not settings:
            return None
        details = {name: getattr(settings, name) for name in cls.FIELDS}
        return cls.objects.filter(**details).first() or cls.objects.create(**details)
