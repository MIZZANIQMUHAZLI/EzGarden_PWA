from django.contrib import admin

from .models import (
    UserProfile,
    Garden,
    GardenCoHost,
    CoHostInvitation,
)


# ============================================================
# USER PROFILE
# ============================================================

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "phone_number",
    )

    search_fields = (
        "user__username",
        "user__email",
        "phone_number",
    )


# ============================================================
# GARDEN
# ============================================================

@admin.register(Garden)
class GardenAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "garden_code",
        "owner",
        "soil_moisture",
        "sensor_valid",
        "control_mode",
        "irrigation_status",
        "fertiliser_status",
        "hardware_connected",
    )

    list_filter = (
        "control_mode",
        "sensor_valid",
        "hardware_connected",
        "irrigation_status",
        "fertiliser_status",
    )

    search_fields = (
        "name",
        "garden_code",
        "owner__username",
        "owner__email",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "last_sensor_update",
    )


# ============================================================
# GARDEN CO-HOST
# ============================================================

@admin.register(GardenCoHost)
class GardenCoHostAdmin(admin.ModelAdmin):

    list_display = (
        "garden",
        "user",
        "added_at",
    )

    search_fields = (
        "garden__name",
        "user__username",
        "user__email",
    )


# ============================================================
# INVITATION
# ============================================================

@admin.register(CoHostInvitation)
class CoHostInvitationAdmin(admin.ModelAdmin):

    list_display = (
        "garden",
        "token",
        "used",
        "created_at",
    )

    list_filter = (
        "used",
    )