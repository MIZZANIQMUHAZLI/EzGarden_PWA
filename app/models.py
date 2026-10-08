
from django.utils import timezone
from django.db import models
from django.contrib.auth.models import User
import uuid


# ============================================================
# USER PROFILE
# ============================================================

class UserProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True
    )

    def __str__(self):
        return self.user.get_full_name() or self.user.username


# ============================================================
# GARDEN
# ============================================================

class Garden(models.Model):

    # --------------------------------------------------------
    # FREQUENCY OPTIONS
    # --------------------------------------------------------

    IRRIGATION_FREQUENCY_CHOICES = [
        ("daily", "Daily"),
        ("3_days", "3 Days"),
        ("5_days", "5 Days"),
        ("weekly", "Weekly"),
    ]

    FERTILISER_FREQUENCY_CHOICES = [
        ("monthly", "Monthly"),
        ("3_months", "3 Months"),
        ("6_months", "6 Months"),
        ("annually", "Annually"),
    ]

    MODE_CHOICES = [
        ("AUTO", "Automatic"),
        ("MANUAL", "Manual"),
    ]

    # --------------------------------------------------------
    # OWNER
    # --------------------------------------------------------

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="gardens"
    )

    # --------------------------------------------------------
    # GARDEN INFORMATION
    # --------------------------------------------------------

    name = models.CharField(
        max_length=100
    )

    garden_code = models.CharField(
        max_length=50,
        unique=True
    )

    # --------------------------------------------------------
    # SOIL SENSOR
    # --------------------------------------------------------

    soil_moisture = models.IntegerField(
        null=True,
        blank=True
    )

    raw_moisture = models.IntegerField(
        null=True,
        blank=True
    )

    sensor_valid = models.BooleanField(
        default=False
    )

    last_sensor_update = models.DateTimeField(
        null=True,
        blank=True
    )

    # --------------------------------------------------------
    # IRRIGATION SETTINGS
    # --------------------------------------------------------

    irrigation_time = models.TimeField(
        null=True,
        blank=True
    )

    irrigation_frequency = models.CharField(
        max_length=20,
        choices=IRRIGATION_FREQUENCY_CHOICES,
        default="daily"
    )

    # --------------------------------------------------------
    # FERTILISATION SETTINGS
    # --------------------------------------------------------

    fertiliser_date = models.DateField(
        null=True,
        blank=True
    )

    fertiliser_time = models.TimeField(
        null=True,
        blank=True
    )

    fertiliser_frequency = models.CharField(
        max_length=20,
        choices=FERTILISER_FREQUENCY_CHOICES,
        default="monthly"
    )

    # --------------------------------------------------------
    # CONTROL MODE
    # --------------------------------------------------------

    control_mode = models.CharField(
        max_length=10,
        choices=MODE_CHOICES,
        default="AUTO"
    )

    # --------------------------------------------------------
    # MANUAL PUMP COMMANDS
    # --------------------------------------------------------

    # Manual command for irrigation / water pump

    manual_irrigation = models.BooleanField(
        default=False
    )

    # Manual command for fertiliser pump

    manual_fertiliser = models.BooleanField(
        default=False
    )

    # --------------------------------------------------------
    # ACTUAL PUMP STATUS
    # --------------------------------------------------------

    # Actual irrigation pump status reported by ESP32

    irrigation_status = models.BooleanField(
        default=False
    )

    # Actual fertiliser pump status reported by ESP32

    fertiliser_status = models.BooleanField(
        default=False
    )

    # --------------------------------------------------------
    # SCHEDULE TRIGGERS
    # --------------------------------------------------------

    irrigation_schedule_due = models.BooleanField(
        default=False
    )

    fertiliser_trigger_id = models.PositiveIntegerField(
        default=0
    )

    # --------------------------------------------------------
    # LAST SCHEDULE EXECUTION
    # --------------------------------------------------------

    last_irrigation_run = models.DateTimeField(
        null=True,
        blank=True
    )

    last_fertiliser_run = models.DateTimeField(
        null=True,
        blank=True
    )

    # --------------------------------------------------------
    # HARDWARE
    # --------------------------------------------------------

    hardware_connected = models.BooleanField(
        default=False
    )

    # --------------------------------------------------------
    # CREATED / UPDATED
    # --------------------------------------------------------

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.name} ({self.garden_code})"


# ============================================================
# CO-HOST
# ============================================================

class GardenCoHost(models.Model):

    garden = models.ForeignKey(
        Garden,
        on_delete=models.CASCADE,
        related_name="cohosts"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="cohosted_gardens"
    )

    added_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = (
            "garden",
            "user"
        )

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"{self.garden.name}"
        )


# ============================================================
# CO-HOST INVITATION
# ============================================================

class CoHostInvitation(models.Model):

    garden = models.ForeignKey(
        Garden,
        on_delete=models.CASCADE,
        related_name="invitations"
    )

    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    used = models.BooleanField(
        default=False
    )

    def __str__(self):
        return (
            f"Invitation for "
            f"{self.garden.name}"
        )


# ============================================================
# SOIL MOISTURE LOG
# ============================================================
#
# Stores soil moisture readings over time.
#
# views.py records a valid reading approximately
# once every 5 minutes.
#
# ============================================================

class MoistureLog(models.Model):

    garden = models.ForeignKey(
        Garden,
        on_delete=models.CASCADE,
        related_name="moisture_logs"
    )

    moisture = models.PositiveSmallIntegerField()

    recorded_at = models.DateTimeField(
        default=timezone.now
    )

    class Meta:

        ordering = [
            "-recorded_at"
        ]

        indexes = [
            models.Index(
                fields=[
                    "garden",
                    "-recorded_at"
                ]
            )
        ]

    def __str__(self):

        return (
            f"{self.garden.name} - "
            f"{self.moisture}% - "
            f"{self.recorded_at}"
        )


# ============================================================
# ACTIVITY LOG
# ============================================================
#
# Stores:
# - Irrigation ON/OFF events
# - Fertilisation ON/OFF events
# - AUTO/MANUAL mode changes
#
# ============================================================

class ActivityLog(models.Model):

    garden = models.ForeignKey(
        Garden,
        on_delete=models.CASCADE,
        related_name="activity_logs"
    )

    event = models.CharField(
        max_length=30
    )

    detail = models.CharField(
        max_length=120
    )

    recorded_at = models.DateTimeField(
        default=timezone.now
    )

    class Meta:

        ordering = [
            "-recorded_at"
        ]

        indexes = [
            models.Index(
                fields=[
                    "garden",
                    "-recorded_at"
                ]
            )
        ]

    def __str__(self):

        return (
            f"{self.garden.name} - "
            f"{self.event} - "
            f"{self.detail}"
        )


# ============================================================
# END OF EZGARDEN MODELS.PY
# ============================================================
