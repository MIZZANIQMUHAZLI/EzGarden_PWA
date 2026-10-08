
from django.urls import path
from . import views


# ============================================================
# EZGARDEN - URL CONFIGURATION
# ============================================================

urlpatterns = [

    # ========================================================
    # AUTHENTICATION
    # ========================================================

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "create/",
        views.create_account,
        name="create_account"
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),


    # ========================================================
    # HOME
    # ========================================================

    path(
        "",
        views.home,
        name="home"
    ),


    # ========================================================
    # GARDEN MANAGEMENT
    # ========================================================

    path(
        "garden/add/",
        views.add_garden,
        name="add_garden"
    ),

    path(
        "garden/<int:garden_id>/edit/",
        views.edit_garden,
        name="edit_garden"
    ),

    path(
        "garden/<int:garden_id>/delete/",
        views.delete_garden,
        name="delete_garden"
    ),


    # ========================================================
    # SCENES
    # ========================================================

    path(
        "scenes/",
        views.scenes,
        name="scenes"
    ),


    # ========================================================
    # PROFILE
    # ========================================================

    path(
        "profile/",
        views.profile,
        name="profile"
    ),


    # ========================================================
    # GARDEN LOG PAGE - NEW
    # ========================================================

    path(
        "log/",
        views.garden_log,
        name="garden_log"
    ),

    path(
        "log/export/",
        views.garden_log_csv,
        name="garden_log_csv"
    ),


    # ========================================================
    # GARDEN / PWA STATUS API
    # ========================================================

    path(
        "api/garden/<str:garden_code>/status/",
        views.garden_status,
        name="garden_status"
    ),


    # ========================================================
    # CONTROL MODE - AUTO / MANUAL
    # ========================================================

    path(
        "api/garden/<str:garden_code>/mode/",
        views.set_control_mode,
        name="set_control_mode"
    ),


    # ========================================================
    # MANUAL IRRIGATION
    # ========================================================

    path(
        "api/garden/<str:garden_code>/irrigation/",
        views.manual_irrigation,
        name="manual_irrigation"
    ),


    # ========================================================
    # MANUAL FERTILISATION
    # ========================================================

    path(
        "api/garden/<str:garden_code>/fertiliser/",
        views.manual_fertiliser,
        name="manual_fertiliser"
    ),


    # ========================================================
    # ESP32 STATUS API
    # ========================================================

    path(
        "api/esp32/status/",
        views.esp32_status,
        name="esp32_status"
    ),


    # ========================================================
    # ESP32 CONTROL API
    # ========================================================

    path(
        "api/esp32/control/",
        views.esp32_control,
        name="esp32_control"
    ),


    # ========================================================
    # CO-HOST INVITATIONS
    # ========================================================

    path(
        "garden/<str:garden_code>/invite/",
        views.create_cohost_invitation,
        name="create_cohost_invitation"
    ),

    path(
        "cohost/<uuid:token>/",
        views.accept_cohost,
        name="accept_cohost"
    ),


    # ========================================================
    # PWA SERVICE WORKER
    # ========================================================

    path(
        "service-worker.js",
        views.service_worker,
        name="service_worker"
    ),

]


# ============================================================
# END OF EZGARDEN URL CONFIGURATION
# ============================================================
