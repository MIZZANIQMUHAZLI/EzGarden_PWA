import json
import calendar

from datetime import datetime, timedelta

from django.contrib import messages

from django.contrib.auth import (
    authenticate,
    login,
    logout,
)

from django.contrib.auth.decorators import login_required

from django.contrib.auth.models import User

from django.contrib.staticfiles import finders

from django.http import JsonResponse, HttpResponse

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)

from django.urls import reverse

from django.utils import timezone

from django.views.decorators.csrf import csrf_exempt

from django.views.decorators.http import (
    require_GET,
    require_POST,
)

from .models import (
    UserProfile,
    Garden,
    GardenCoHost,
    CoHostInvitation,
    MoistureLog,
    ActivityLog,
)


# ============================================================
# HELPER
# GET GARDENS AVAILABLE TO USER
# ============================================================

def get_user_gardens(user):

    owned = Garden.objects.filter(
        owner=user
    )

    cohosted = Garden.objects.filter(
        cohosts__user=user
    )

    return (
        owned | cohosted
    ).distinct()


# ============================================================
# LOGIN
# ============================================================

def login_view(request):

    if request.user.is_authenticated:

        return redirect(
            "home"
        )

    if request.method == "POST":

        email = (
            request.POST
            .get("email", "")
            .strip()
            .lower()
        )

        password = request.POST.get(
            "password",
            ""
        )

        try:

            user_record = User.objects.get(
                email__iexact=email
            )

        except User.DoesNotExist:

            messages.error(
                request,
                "Invalid email or password."
            )

            return render(
                request,
                "app/authentication/login.html"
            )

        user = authenticate(
            request,
            username=user_record.username,
            password=password
        )

        if user is not None:

            login(
                request,
                user
            )

            return redirect(
                "home"
            )

        messages.error(
            request,
            "Invalid email or password."
        )

    return render(
        request,
        "app/authentication/login.html"
    )


# ============================================================
# CREATE ACCOUNT
# ============================================================

def create_account(request):

    if request.user.is_authenticated:

        return redirect(
            "home"
        )

    if request.method == "POST":

        first_name = (
            request.POST
            .get("first_name", "")
            .strip()
        )

        last_name = (
            request.POST
            .get("last_name", "")
            .strip()
        )

        email = (
            request.POST
            .get("email", "")
            .strip()
            .lower()
        )

        phone = (
            request.POST
            .get("phone", "")
            .strip()
        )

        password = request.POST.get(
            "password",
            ""
        )

        confirm_password = request.POST.get(
            "confirm_password",
            ""
        )

        # ----------------------------------------------------
        # REQUIRED FIELDS
        # ----------------------------------------------------

        if not all([
            first_name,
            last_name,
            email,
            phone,
            password,
            confirm_password,
        ]):

            messages.error(
                request,
                "Please complete all fields."
            )

            return render(
                request,
                "app/authentication/create.html"
            )

        # ----------------------------------------------------
        # PASSWORD CHECK
        # ----------------------------------------------------

        if password != confirm_password:

            messages.error(
                request,
                "Passwords do not match."
            )

            return render(
                request,
                "app/authentication/create.html"
            )

        # ----------------------------------------------------
        # EMAIL CHECK
        # ----------------------------------------------------

        if User.objects.filter(
            email__iexact=email
        ).exists():

            messages.error(
                request,
                "An account with this email already exists."
            )

            return render(
                request,
                "app/authentication/create.html"
            )

        # ----------------------------------------------------
        # CREATE USER
        # ----------------------------------------------------

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )

        # ----------------------------------------------------
        # CREATE PROFILE
        # ----------------------------------------------------

        UserProfile.objects.create(
            user=user,
            phone_number=phone
        )

        messages.success(
            request,
            "Account created successfully. Please login."
        )

        return redirect(
            "login"
        )

    return render(
        request,
        "app/authentication/create.html"
    )


# ============================================================
# LOGOUT
# ============================================================

@login_required
def logout_view(request):

    logout(
        request
    )

    return redirect(
        "login"
    )


# ============================================================
# HOME
# ============================================================

@login_required
def home(request):

    gardens = get_user_gardens(
        request.user
    )

    return render(
        request,
        "app/general/index.html",
        {
            "gardens": gardens,
        }
    )


# ============================================================
# ADD GARDEN
# ============================================================

@login_required
def add_garden(request):

    if request.method == "POST":

        garden_name = (
            request.POST
            .get("garden_name", "")
            .strip()
        )

        garden_code = (
            request.POST
            .get("garden_code", "")
            .strip()
            .upper()
        )

        irrigation_time = request.POST.get(
            "irrigation_time"
        )

        irrigation_frequency = request.POST.get(
            "irrigation_frequency"
        )

        fertiliser_date = request.POST.get(
            "fertiliser_date"
        )

        fertiliser_time = request.POST.get(
            "fertiliser_time"
        )

        fertiliser_frequency = request.POST.get(
            "fertiliser_frequency"
        )

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        if not garden_name:

            messages.error(
                request,
                "Please enter a garden name."
            )

            return render(
                request,
                "app/general/add_garden.html"
            )

        if not garden_code:

            messages.error(
                request,
                "Please enter the Garden Code."
            )

            return render(
                request,
                "app/general/add_garden.html"
            )

        if Garden.objects.filter(
            garden_code=garden_code
        ).exists():

            messages.error(
                request,
                "This Garden Code is already registered."
            )

            return render(
                request,
                "app/general/add_garden.html"
            )

        if not fertiliser_date:

            messages.error(
                request,
                "Please select the fertilisation date."
            )

            return render(
                request,
                "app/general/add_garden.html"
            )

        # ----------------------------------------------------
        # CREATE GARDEN
        # ----------------------------------------------------

        Garden.objects.create(

            owner=request.user,

            name=garden_name,

            garden_code=garden_code,

            irrigation_time=(
                irrigation_time
                if irrigation_time
                else None
            ),

            irrigation_frequency=(
                irrigation_frequency
                or "daily"
            ),

            fertiliser_date=(
                fertiliser_date
                if fertiliser_date
                else None
            ),

            fertiliser_time=(
                fertiliser_time
                if fertiliser_time
                else None
            ),

            fertiliser_frequency=(
                fertiliser_frequency
                or "monthly"
            ),
        )

        messages.success(
            request,
            "Garden added successfully."
        )

        return redirect(
            "home"
        )

    return render(
        request,
        "app/general/add_garden.html"
    )


# ============================================================
# EDIT GARDEN
# OWNER + CO-HOST CAN EDIT
# ============================================================

@login_required
def edit_garden(request, garden_id):

    # Owner or co-host can access this garden
    garden = get_object_or_404(
        get_user_gardens(request.user),
        id=garden_id
    )

    if request.method == "POST":

        garden.name = (
            request.POST
            .get("garden_name", garden.name)
            .strip()
        )

        irrigation_time = request.POST.get(
            "irrigation_time"
        )

        irrigation_frequency = request.POST.get(
            "irrigation_frequency"
        )

        fertiliser_date = request.POST.get(
            "fertiliser_date"
        )

        fertiliser_time = request.POST.get(
            "fertiliser_time"
        )

        fertiliser_frequency = request.POST.get(
            "fertiliser_frequency"
        )

        # ----------------------------------------------------
        # IRRIGATION SETTINGS
        # ----------------------------------------------------

        garden.irrigation_time = (
            irrigation_time
            if irrigation_time
            else None
        )

        if irrigation_frequency:
            garden.irrigation_frequency = (
                irrigation_frequency
            )

        # ----------------------------------------------------
        # FERTILISATION SETTINGS
        # ----------------------------------------------------

        garden.fertiliser_date = (
            fertiliser_date
            if fertiliser_date
            else None
        )

        garden.fertiliser_time = (
            fertiliser_time
            if fertiliser_time
            else None
        )

        if fertiliser_frequency:
            garden.fertiliser_frequency = (
                fertiliser_frequency
            )

        garden.save()

        messages.success(
            request,
            "Garden settings updated successfully."
        )

        return redirect("home")

    return render(
        request,
        "app/general/edit_garden.html",
        {
            "garden": garden,
        }
    )


# ============================================================
# DELETE GARDEN
# OWNER ONLY
# ============================================================

@login_required
@require_POST
def delete_garden(request, garden_id):

    garden = get_object_or_404(
        Garden,
        id=garden_id,
        owner=request.user
    )

    garden_name = garden.name

    garden.delete()

    messages.success(
        request,
        f"{garden_name} has been deleted successfully."
    )

    return redirect("home")


# ============================================================
# SCENES
# ============================================================

@login_required
def scenes(request):

    gardens = get_user_gardens(
        request.user
    )

    selected = None

    garden_code = request.GET.get(
        "garden"
    )

    if garden_code:

        selected = gardens.filter(
            garden_code=garden_code
        ).first()

    if selected is None:
        selected = gardens.first()

    return render(
        request,
        "app/general/scenes.html",
        {
            "gardens": gardens,
            "selected": selected,
        }
    )


# ============================================================
# PROFILE
# ============================================================

@login_required
def profile(request):

    profile_data, created = (
        UserProfile.objects.get_or_create(
            user=request.user
        )
    )

    # --------------------------------------------------------
    # GARDENS OWNED BY USER
    # --------------------------------------------------------

    owned_gardens = (
        Garden.objects.filter(
            owner=request.user
        )
        .select_related("owner")
    )

    # --------------------------------------------------------
    # CO-HOSTS ADDED TO USER'S GARDENS
    # --------------------------------------------------------

    cohosts = (
        GardenCoHost.objects.filter(
            garden__owner=request.user
        )
        .select_related(
            "user",
            "garden"
        )
    )

    # --------------------------------------------------------
    # GARDENS WHERE USER IS A CO-HOST
    # --------------------------------------------------------

    cohost_memberships = (
        GardenCoHost.objects.filter(
            user=request.user
        )
        .select_related(
            "garden",
            "garden__owner"
        )
    )

    return render(
        request,
        "app/general/profile.html",
        {
            "profile_data": profile_data,
            "owned_gardens": owned_gardens,
            "cohosts": cohosts,
            "cohost_memberships": cohost_memberships,
        }
    )


# ============================================================
# SET CONTROL MODE
# AUTO / MANUAL
# OWNER + CO-HOST
# ============================================================

@login_required
@require_POST
def set_control_mode(request, garden_code):

    garden = get_object_or_404(
        get_user_gardens(request.user),
        garden_code=garden_code
    )

    try:
        data = json.loads(request.body)

    except json.JSONDecodeError:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON."
            },
            status=400
        )

    mode = (
        data.get("mode", "")
        .upper()
    )

    if mode not in ["AUTO", "MANUAL"]:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid mode."
            },
            status=400
        )

    # --------------------------------------------------------
    # REMEMBER PREVIOUS MODE FOR ACTIVITY LOG
    # --------------------------------------------------------

    previous_mode = garden.control_mode

    # --------------------------------------------------------
    # UPDATE MODE
    # --------------------------------------------------------

    garden.control_mode = mode

    # When switching back to AUTO,
    # clear both manual commands.

    if mode == "AUTO":

        garden.manual_irrigation = False
        garden.manual_fertiliser = False

    garden.save(
        update_fields=[
            "control_mode",
            "manual_irrigation",
            "manual_fertiliser",
            "updated_at",
        ]
    )

    # --------------------------------------------------------
    # SAVE MODE CHANGE TO ACTIVITY LOG
    # --------------------------------------------------------

    if previous_mode != mode:

        ActivityLog.objects.create(
            garden=garden,
            event="MODE",
            detail=f"Mode changed to {mode}"
        )

    return JsonResponse(
        {
            "success": True,
            "mode": garden.control_mode,
        }
    )


# ============================================================
# MANUAL IRRIGATION
# OWNER + CO-HOST
# ============================================================

@login_required
@require_POST
def manual_irrigation(request, garden_code):

    garden = get_object_or_404(
        get_user_gardens(request.user),
        garden_code=garden_code
    )

    # --------------------------------------------------------
    # CHECK CONTROL MODE
    # --------------------------------------------------------

    if garden.control_mode != "MANUAL":

        return JsonResponse(
            {
                "success": False,
                "message": (
                    "Irrigation can only be manually "
                    "controlled in Manual mode."
                ),
            },
            status=400
        )

    # --------------------------------------------------------
    # READ JSON COMMAND
    # --------------------------------------------------------

    try:

        data = json.loads(request.body)

    except json.JSONDecodeError:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON."
            },
            status=400
        )

    command = data.get("on")

    if not isinstance(command, bool):

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid irrigation command."
            },
            status=400
        )

    # --------------------------------------------------------
    # UPDATE IRRIGATION COMMAND
    # --------------------------------------------------------

    garden.manual_irrigation = command

    # Never allow irrigation and fertilisation
    # to be manually activated simultaneously.

    if command:

        garden.manual_fertiliser = False

    garden.save(
        update_fields=[
            "manual_irrigation",
            "manual_fertiliser",
            "updated_at",
        ]
    )

    return JsonResponse(
        {
            "success": True,
            "manual_irrigation": (
                garden.manual_irrigation
            ),
            "manual_fertiliser": (
                garden.manual_fertiliser
            ),
        }
    )


# ============================================================
# MANUAL FERTILISATION
# OWNER + CO-HOST
# ============================================================

@login_required
@require_POST
def manual_fertiliser(request, garden_code):

    garden = get_object_or_404(
        get_user_gardens(request.user),
        garden_code=garden_code
    )

    # --------------------------------------------------------
    # CHECK CONTROL MODE
    # --------------------------------------------------------

    if garden.control_mode != "MANUAL":

        return JsonResponse(
            {
                "success": False,
                "message": (
                    "Fertiliser can only be manually "
                    "controlled in Manual mode."
                ),
            },
            status=400
        )

    # --------------------------------------------------------
    # READ JSON COMMAND
    # --------------------------------------------------------

    try:

        data = json.loads(request.body)

    except json.JSONDecodeError:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON."
            },
            status=400
        )

    command = data.get("on")

    if not isinstance(command, bool):

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid fertiliser command."
            },
            status=400
        )

    # --------------------------------------------------------
    # UPDATE FERTILISATION COMMAND
    # --------------------------------------------------------

    garden.manual_fertiliser = command

    # Never allow fertilisation and irrigation
    # to be manually activated simultaneously.

    if command:

        garden.manual_irrigation = False

    garden.save(
        update_fields=[
            "manual_irrigation",
            "manual_fertiliser",
            "updated_at",
        ]
    )

    return JsonResponse(
        {
            "success": True,
            "manual_irrigation": (
                garden.manual_irrigation
            ),
            "manual_fertiliser": (
                garden.manual_fertiliser
            ),
        }
    )


# ============================================================
# PWA LIVE GARDEN STATUS
# ============================================================

@login_required
@require_GET
def garden_status(request, garden_code):

    garden = get_object_or_404(
        get_user_gardens(request.user),
        garden_code=garden_code
    )

    # ========================================================
    # SENSOR FRESHNESS CHECK
    # ========================================================
    #
    # The ESP32 updates last_sensor_update whenever it sends
    # /api/esp32/status/.
    #
    # If no update has been received for more than 15 seconds,
    # the ESP32/sensor is treated as disconnected.
    #
    # This prevents old readings from remaining visible
    # after the ESP32 is unplugged.
    # ========================================================

    SENSOR_TIMEOUT_SECONDS = 30

    sensor_is_fresh = False

    if garden.last_sensor_update:

        time_since_update = (
            timezone.now()
            - garden.last_sensor_update
        ).total_seconds()

        sensor_is_fresh = (
            time_since_update
            <= SENSOR_TIMEOUT_SECONDS
        )

    # --------------------------------------------------------
    # VALID SENSOR STATUS
    # --------------------------------------------------------

    effective_sensor_valid = (
        bool(garden.sensor_valid)
        and garden.soil_moisture is not None
        and sensor_is_fresh
    )

    # --------------------------------------------------------
    # HARDWARE CONNECTION STATUS
    # --------------------------------------------------------

    effective_hardware_connected = (
        bool(garden.hardware_connected)
        and sensor_is_fresh
    )

    # --------------------------------------------------------
    # PREVENT STALE SENSOR READINGS
    # --------------------------------------------------------

    if effective_sensor_valid:

        soil_moisture = garden.soil_moisture

        raw_moisture = garden.raw_moisture

    else:

        soil_moisture = None

        raw_moisture = None

    # --------------------------------------------------------
    # RETURN LIVE STATUS TO PWA
    # --------------------------------------------------------

    return JsonResponse(
        {
            "success": True,

            "garden_code": (
                garden.garden_code
            ),

            "garden_name": (
                garden.name
            ),

            "sensor_valid": (
                effective_sensor_valid
            ),

            "soil_moisture": (
                soil_moisture
            ),

            "raw_moisture": (
                raw_moisture
            ),

            "mode": (
                garden.control_mode
            ),

            "irrigation_status": (
                garden.irrigation_status
            ),

            "fertiliser_status": (
                garden.fertiliser_status
            ),

            "hardware_connected": (
                effective_hardware_connected
            ),

            "fertiliser_date": (
                garden.fertiliser_date.isoformat()
                if garden.fertiliser_date
                else None
            ),

            "fertiliser_time": (
                garden.fertiliser_time.strftime(
                    "%H:%M"
                )
                if garden.fertiliser_time
                else None
            ),

            "fertiliser_frequency": (
                garden.fertiliser_frequency
            ),

            "fertiliser_frequency_display": (
                garden.get_fertiliser_frequency_display()
            ),
        }
    )


# ============================================================
# COMBINE DATE AND TIME
# ============================================================

def make_local_datetime(date_value, time_value):
    """
    Combine a date and time into a
    timezone-aware datetime.
    """

    if not date_value or not time_value:
        return None

    combined = datetime.combine(
        date_value,
        time_value
    )

    if timezone.is_naive(combined):
        combined = timezone.make_aware(
            combined,
            timezone.get_current_timezone()
        )

    return combined


# ============================================================
# ADD MONTHS SAFELY
# ============================================================

def add_months(date_value, months):
    """
    Add months while keeping the date valid.

    Example:
    31 January + 1 month becomes
    the last valid day of February.
    """

    month_index = (
        date_value.month - 1 + months
    )

    year = (
        date_value.year
        + month_index // 12
    )

    month = (
        month_index % 12 + 1
    )

    last_day = calendar.monthrange(
        year,
        month
    )[1]

    day = min(
        date_value.day,
        last_day
    )

    return date_value.replace(
        year=year,
        month=month,
        day=day
    )


# ============================================================
# IRRIGATION FREQUENCY
# ============================================================

def get_irrigation_days(frequency):
    """
    Convert irrigation frequency into days.
    """

    frequency_days = {
        "daily": 1,
        "3_days": 3,
        "5_days": 5,
        "weekly": 7,
    }

    return frequency_days.get(
        frequency,
        1
    )


# ============================================================
# FERTILISATION FREQUENCY
# ============================================================

def get_fertiliser_months(frequency):
    """
    Convert fertilisation frequency into months.
    """

    frequency_months = {
        "monthly": 1,
        "3_months": 3,
        "6_months": 6,
        "annually": 12,
    }

    return frequency_months.get(
        frequency,
        1
    )


# ============================================================
# CHECK AUTOMATIC IRRIGATION SCHEDULE
# ============================================================

def check_irrigation_schedule(garden):
    """
    Check whether scheduled irrigation should start.

    When this returns True, the ESP32 starts
    its scheduled irrigation timer.

    ESP32 scheduled irrigation duration:
    60 seconds.

    Soil-moisture-based irrigation remains
    independent.
    """

    # --------------------------------------------------------
    # CHECK IRRIGATION TIME
    # --------------------------------------------------------

    if not garden.irrigation_time:
        return False

    now = timezone.localtime()

    # --------------------------------------------------------
    # GET IRRIGATION FREQUENCY
    # --------------------------------------------------------

    interval_days = get_irrigation_days(
        garden.irrigation_frequency
    )

    # --------------------------------------------------------
    # GET GARDEN CREATION DATE
    # --------------------------------------------------------

    created_local = timezone.localtime(
        garden.created_at
    )

    anchor_date = created_local.date()

    days_since_anchor = (
        now.date() - anchor_date
    ).days

    if days_since_anchor < 0:
        return False

    # --------------------------------------------------------
    # CALCULATE SCHEDULED DATE
    # --------------------------------------------------------

    completed_intervals = (
        days_since_anchor // interval_days
    )

    scheduled_date = (
        anchor_date
        + timedelta(
            days=(
                completed_intervals
                * interval_days
            )
        )
    )

    # --------------------------------------------------------
    # COMBINE SCHEDULED DATE AND TIME
    # --------------------------------------------------------

    scheduled_datetime = make_local_datetime(
        scheduled_date,
        garden.irrigation_time
    )

    if not scheduled_datetime:
        return False

    # --------------------------------------------------------
    # CHECK WHETHER SCHEDULE IS DUE
    # --------------------------------------------------------

    if now < scheduled_datetime:
        return False

    # --------------------------------------------------------
    # PREVENT DUPLICATE TRIGGERS
    # --------------------------------------------------------

    if garden.last_irrigation_run:

        last_run = timezone.localtime(
            garden.last_irrigation_run
        )

        if last_run >= scheduled_datetime:
            return False

    # --------------------------------------------------------
    # SAVE LAST IRRIGATION RUN
    # --------------------------------------------------------

    garden.last_irrigation_run = now

    garden.save(
        update_fields=[
            "last_irrigation_run",
            "updated_at",
        ]
    )

    return True


# ============================================================
# CHECK AUTOMATIC FERTILISATION SCHEDULE
# ============================================================

def check_fertiliser_schedule(garden):
    """
    Check fertilisation date, time and frequency.

    When a fertilisation event becomes due,
    fertiliser_trigger_id increases.

    ESP32 detects the new trigger ID
    and runs fertilisation for 30 seconds.
    """

    # --------------------------------------------------------
    # CHECK FERTILISATION DATE AND TIME
    # --------------------------------------------------------

    if not garden.fertiliser_date:
        return False

    if not garden.fertiliser_time:
        return False

    now = timezone.localtime()

    # --------------------------------------------------------
    # GET FERTILISATION FREQUENCY
    # --------------------------------------------------------

    interval_months = get_fertiliser_months(
        garden.fertiliser_frequency
    )

    scheduled_date = garden.fertiliser_date

    if scheduled_date > now.date():
        return False

    # --------------------------------------------------------
    # CALCULATE NEXT RECURRING DATE
    # --------------------------------------------------------

    while True:

        next_date = add_months(
            scheduled_date,
            interval_months
        )

        if next_date > now.date():
            break

        scheduled_date = next_date

    # --------------------------------------------------------
    # COMBINE DATE AND TIME
    # --------------------------------------------------------

    scheduled_datetime = make_local_datetime(
        scheduled_date,
        garden.fertiliser_time
    )

    if not scheduled_datetime:
        return False

    # --------------------------------------------------------
    # CHECK WHETHER SCHEDULE IS DUE
    # --------------------------------------------------------

    if now < scheduled_datetime:
        return False

    # --------------------------------------------------------
    # PREVENT DUPLICATE TRIGGERS
    # --------------------------------------------------------

    if garden.last_fertiliser_run:

        last_run = timezone.localtime(
            garden.last_fertiliser_run
        )

        if last_run >= scheduled_datetime:
            return False

    # --------------------------------------------------------
    # CREATE NEW FERTILISATION TRIGGER
    # --------------------------------------------------------

    garden.fertiliser_trigger_id += 1

    garden.last_fertiliser_run = now

    garden.save(
        update_fields=[
            "fertiliser_trigger_id",
            "last_fertiliser_run",
            "updated_at",
        ]
    )

    return True


# ============================================================
# ESP32 CONTROL API
# ============================================================
#
# ESP32 sends:
#
# GET /api/esp32/control/?garden_code=GARDEN001
#
# Django returns:
# - AUTO / MANUAL mode
# - Manual irrigation command
# - Manual fertilisation command
# - Scheduled irrigation trigger
# - Scheduled fertilisation trigger ID
#
# ============================================================

@csrf_exempt
@require_GET
def esp32_control(request):

    # --------------------------------------------------------
    # GET GARDEN CODE
    # --------------------------------------------------------

    garden_code = (
        request.GET
        .get("garden_code", "")
        .strip()
        .upper()
    )

    if not garden_code:

        return JsonResponse(
            {
                "error": "garden_code is required"
            },
            status=400
        )

    # --------------------------------------------------------
    # FIND GARDEN
    # --------------------------------------------------------

    try:

        garden = Garden.objects.get(
            garden_code=garden_code
        )

    except Garden.DoesNotExist:

        return JsonResponse(
            {
                "error": "Garden not found"
            },
            status=404
        )

    # --------------------------------------------------------
    # AUTOMATIC IRRIGATION SCHEDULE
    # --------------------------------------------------------

    irrigation_due = False

    if garden.control_mode == "AUTO":

        irrigation_due = check_irrigation_schedule(
            garden
        )

        # Preserve the existing behaviour:
        # fertilisation schedule is checked in AUTO.

        check_fertiliser_schedule(
            garden
        )

    # --------------------------------------------------------
    # REFRESH DATABASE VALUES
    # --------------------------------------------------------

    garden.refresh_from_db()

    # --------------------------------------------------------
    # SEND CONTROL DATA TO ESP32
    # --------------------------------------------------------

    return JsonResponse(
        {
            "garden_code": garden.garden_code,

            "mode": garden.control_mode,

            "manual_irrigation": (
                garden.manual_irrigation
            ),

            "manual_fertiliser": (
                garden.manual_fertiliser
            ),

            "irrigation_schedule_due": (
                irrigation_due
            ),

            "fertiliser_trigger_id": (
                garden.fertiliser_trigger_id
            ),
        }
    )


# ============================================================
# ESP32 STATUS API
# ============================================================
#
# ESP32 sends:
#
# POST /api/esp32/status/
#
# This function:
# 1. Updates live sensor readings
# 2. Updates irrigation status
# 3. Updates fertilisation status
# 4. Records soil moisture every 5 minutes
# 5. Records irrigation ON/OFF events
# 6. Records fertilisation ON/OFF events
#
# ============================================================

@csrf_exempt
@require_POST
def esp32_status(request):

    # --------------------------------------------------------
    # READ JSON DATA
    # --------------------------------------------------------

    try:

        data = json.loads(
            request.body
        )

    except (json.JSONDecodeError, UnicodeDecodeError):

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON."
            },
            status=400
        )

    if not isinstance(data, dict):

        return JsonResponse(
            {
                "success": False,
                "message": "Expected a JSON object."
            },
            status=400
        )

    # --------------------------------------------------------
    # GET GARDEN CODE
    # --------------------------------------------------------

    garden_code = (
        str(
            data.get("garden_code", "")
        )
        .strip()
        .upper()
    )

    if not garden_code:

        return JsonResponse(
            {
                "success": False,
                "message": "garden_code is required."
            },
            status=400
        )

    # --------------------------------------------------------
    # FIND GARDEN
    # --------------------------------------------------------

    try:

        garden = Garden.objects.get(
            garden_code=garden_code
        )

    except Garden.DoesNotExist:

        return JsonResponse(
            {
                "success": False,
                "message": "Unknown Garden Code."
            },
            status=404
        )

    # ========================================================
    # REMEMBER PREVIOUS OUTPUT STATES
    # ========================================================

    previous_irrigation = (
        garden.irrigation_status
    )

    previous_fertiliser = (
        garden.fertiliser_status
    )

    # ========================================================
    # UPDATE SOIL MOISTURE SENSOR
    # ========================================================

    sensor_valid = (
    data.get("sensor_valid") is True
    and isinstance(data.get("soil_moisture"), (int, float))
    and not isinstance(data.get("soil_moisture"), bool)
    and 0 <= data["soil_moisture"] <= 100
    )

    garden.sensor_valid = sensor_valid

    if sensor_valid:

        moisture = data.get(
            "soil_moisture"
        )

        raw = data.get(
            "raw_moisture"
        )

        # ----------------------------------------------------
        # SOIL MOISTURE PERCENTAGE
        # ----------------------------------------------------

        if moisture is not None:

            try:

                moisture = int(moisture)

                garden.soil_moisture = max(
                    0,
                    min(100, moisture)
                )

            except (TypeError, ValueError):

                pass

        # ----------------------------------------------------
        # RAW SOIL MOISTURE VALUE
        # ----------------------------------------------------

        if raw is not None:

            try:

                garden.raw_moisture = int(raw)

            except (TypeError, ValueError):

                pass

    else:

        garden.soil_moisture = None

        garden.raw_moisture = None

    # ========================================================
    # UPDATE IRRIGATION STATUS
    # ========================================================

    garden.irrigation_status = bool(
        data.get(
            "irrigation_status",
            False
        )
    )

    # ========================================================
    # UPDATE FERTILISATION STATUS
    # ========================================================

    garden.fertiliser_status = bool(
        data.get(
            "fertiliser_status",
            False
        )
    )

    # ========================================================
    # UPDATE HARDWARE CONNECTION
    # ========================================================

    garden.hardware_connected = True

    garden.last_sensor_update = (
        timezone.now()
    )

    # ========================================================
    # SAVE LATEST GARDEN STATUS
    # ========================================================

    garden.save()

    # ========================================================
    # NEW FEATURE: SOIL MOISTURE HISTORY
    # ========================================================
    #
    # ESP32 sends updates frequently.
    #
    # To avoid excessive database records,
    # save one valid moisture reading every 5 minutes.
    #
    # ========================================================

    if (
        garden.sensor_valid
        and garden.soil_moisture is not None
    ):

        last_sample = (
            MoistureLog.objects.filter(
                garden=garden
            )
            .order_by("-recorded_at")
            .first()
        )

        save_new_reading = False

        if last_sample is None:

            save_new_reading = True

        else:

            time_since_last_sample = (
                timezone.now()
                - last_sample.recorded_at
            )

            if time_since_last_sample >= timedelta(
                minutes=5
            ):

                save_new_reading = True

        if save_new_reading:

            MoistureLog.objects.create(
                garden=garden,
                moisture=garden.soil_moisture
            )

    # ========================================================
    # NEW FEATURE: IRRIGATION ACTIVITY LOG
    # ========================================================
    #
    # Record only when the reported output state changes.
    #
    # ========================================================

    if (
        previous_irrigation
        != garden.irrigation_status
    ):

        if garden.irrigation_status:

            irrigation_message = (
                "Irrigation started"
            )

        else:

            irrigation_message = (
                "Irrigation stopped"
            )

        ActivityLog.objects.create(
            garden=garden,
            event="IRRIGATION",
            detail=irrigation_message
        )

    # ========================================================
    # NEW FEATURE: FERTILISATION ACTIVITY LOG
    # ========================================================

    if (
        previous_fertiliser
        != garden.fertiliser_status
    ):

        if garden.fertiliser_status:

            fertiliser_message = (
                "Fertilisation started"
            )

        else:

            fertiliser_message = (
                "Fertilisation stopped"
            )

        ActivityLog.objects.create(
            garden=garden,
            event="FERTILISATION",
            detail=fertiliser_message
        )

    # ========================================================
    # RETURN RESPONSE TO ESP32
    # ========================================================

    return JsonResponse(
        {
            "success": True,
            "message": "Status updated."
        }
    )


# ============================================================
# CREATE CO-HOST INVITATION
# OWNER ONLY
# ============================================================

@login_required
@require_POST
def create_cohost_invitation(
    request,
    garden_code
):

    garden = get_object_or_404(
        Garden,
        garden_code=garden_code,
        owner=request.user
    )

    invitation = (
        CoHostInvitation.objects.create(
            garden=garden
        )
    )

    invite_url = request.build_absolute_uri(
        reverse(
            "accept_cohost",
            args=[
                invitation.token
            ]
        )
    )

    return JsonResponse(
        {
            "success": True,
            "invite_url": invite_url,
        }
    )


# ============================================================
# ACCEPT CO-HOST INVITATION
# ============================================================

@login_required
def accept_cohost(
    request,
    token
):

    invitation = get_object_or_404(
        CoHostInvitation,
        token=token,
        used=False
    )

    if (
        invitation.garden.owner
        ==
        request.user
    ):

        messages.error(
            request,
            "You already own this garden."
        )

        return redirect(
            "profile"
        )

    GardenCoHost.objects.get_or_create(
        garden=invitation.garden,
        user=request.user,
    )

    invitation.used = True

    invitation.save(
        update_fields=[
            "used"
        ]
    )

    messages.success(
        request,
        "You have been added as a co-host."
    )

    return redirect(
        "home"
    )


# ============================================================
# PWA SERVICE WORKER
# ============================================================

def service_worker(request):

    service_worker_path = finders.find(
        "app/service-worker.js"
    )

    if not service_worker_path:

        return HttpResponse(
            "// Service Worker not found",
            content_type="application/javascript",
            status=404
        )

    with open(
        service_worker_path,
        "r",
        encoding="utf-8"
    ) as file:

        javascript = file.read()

    response = HttpResponse(
        javascript,
        content_type="application/javascript"
    )

    response["Service-Worker-Allowed"] = "/"

    response["Cache-Control"] = (
        "no-cache, no-store, must-revalidate"
    )

    return response


# ============================================================
# GARDEN LOG PAGE
# ============================================================
#
# Features:
# - Select garden
# - View soil moisture history
# - Filter by 1, 7, or 30 days
# - View irrigation activity
# - View fertilisation activity
# - View AUTO/MANUAL changes
#
# ============================================================

@login_required
def garden_log(request):

    # --------------------------------------------------------
    # GET GARDENS AVAILABLE TO USER
    # --------------------------------------------------------

    gardens = get_user_gardens(
        request.user
    )

    # --------------------------------------------------------
    # SELECT GARDEN
    # --------------------------------------------------------

    selected = gardens.filter(
        garden_code=request.GET.get(
            "garden",
            ""
        )
    ).first()

    if selected is None:

        selected = gardens.first()

    # --------------------------------------------------------
    # DATE FILTER
    # --------------------------------------------------------

    days = request.GET.get(
        "days",
        "7"
    )

    if days not in (
        "1",
        "7",
        "30"
    ):

        days = "7"

    cutoff = (
        timezone.now()
        - timedelta(
            days=int(days)
        )
    )

    # --------------------------------------------------------
    # DEFAULT EMPTY DATA
    # --------------------------------------------------------

    readings = []

    activities = []

    # --------------------------------------------------------
    # GET GARDEN HISTORY
    # --------------------------------------------------------

    if selected:

        readings = list(
            MoistureLog.objects.filter(
                garden=selected,
                recorded_at__gte=cutoff
            )
            .order_by("recorded_at")
            .values(
                "recorded_at",
                "moisture"
            )[:9000]
        )

        activities = (
            ActivityLog.objects.filter(
                garden=selected,
                recorded_at__gte=cutoff
            )
            .order_by("-recorded_at")[:100]
        )

    # --------------------------------------------------------
    # PREPARE CHART DATA
    # --------------------------------------------------------

    chart_data = [
        {
            "time": timezone.localtime(
                row["recorded_at"]
            ).strftime(
                "%d %b %H:%M"
            ),

            "moisture": row["moisture"],
        }
        for row in readings
    ]

    sensor_display = get_garden_sensor_display(selected)

    # --------------------------------------------------------
    # RENDER LOG PAGE
    # --------------------------------------------------------

    return render(
        request,
        "app/general/log.html",
        {
            "gardens": gardens,

            "selected": selected,

            "days": days,

            "activities": activities,

            "chart_data": chart_data,

            "latest_moisture": sensor_display["latest_moisture"],
            
            "moisture_display": sensor_display["moisture_display"],
            
            "sensor_status": sensor_display["sensor_status"],

            "reading_count": len(readings),
        }
    )


# ============================================================
# GARDEN LOG CSV EXPORT
# ============================================================
#
# Exports:
# - Soil moisture readings
# - Irrigation activity
# - Fertilisation activity
# - AUTO/MANUAL changes
#
# Last 30 days of available records.
#
# ============================================================

@login_required
def garden_log_csv(request):

    import csv

    # --------------------------------------------------------
    # GET SELECTED GARDEN
    # --------------------------------------------------------

    garden = get_object_or_404(
        get_user_gardens(
            request.user
        ),
        garden_code=request.GET.get(
            "garden",
            ""
        )
    )

    # --------------------------------------------------------
    # CREATE CSV RESPONSE
    # --------------------------------------------------------

    response = HttpResponse(
        content_type="text/csv"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="ezgarden_'
        f'{garden.garden_code}_log.csv"'
    )

    writer = csv.writer(
        response
    )

    # --------------------------------------------------------
    # CSV HEADER
    # --------------------------------------------------------

    writer.writerow(
        [
            "Timestamp",
            "Record Type",
            "Moisture (%)",
            "Event",
            "Detail",
        ]
    )

    # --------------------------------------------------------
    # EXPORT LAST 30 DAYS
    # --------------------------------------------------------

    cutoff = (
        timezone.now()
        - timedelta(days=30)
    )

    rows = []

    # --------------------------------------------------------
    # ADD MOISTURE RECORDS
    # --------------------------------------------------------

    moisture_records = (
        MoistureLog.objects.filter(
            garden=garden,
            recorded_at__gte=cutoff
        )
    )

    for item in moisture_records:

        rows.append(
            (
                item.recorded_at,
                "Moisture",
                item.moisture,
                "",
                "",
            )
        )

    # --------------------------------------------------------
    # ADD ACTIVITY RECORDS
    # --------------------------------------------------------

    activity_records = (
        ActivityLog.objects.filter(
            garden=garden,
            recorded_at__gte=cutoff
        )
    )

    for item in activity_records:

        rows.append(
            (
                item.recorded_at,
                "Activity",
                "",
                item.event,
                item.detail,
            )
        )

    # --------------------------------------------------------
    # SORT RECORDS BY TIMESTAMP
    # --------------------------------------------------------

    rows.sort(
        key=lambda row: row[0]
    )

    # --------------------------------------------------------
    # WRITE CSV RECORDS
    # --------------------------------------------------------

    for (
        recorded_at,
        kind,
        moisture,
        event,
        detail
    ) in rows:

        writer.writerow(
            [
                timezone.localtime(
                    recorded_at
                ).isoformat(),

                kind,

                moisture,

                event,

                detail,
            ]
        )

    return response



# ============================================================
# GARDEN LOG - LIVE DATA API
# ============================================================

@login_required
@require_GET
def garden_log_live(request):

    garden_code = request.GET.get("garden", "").strip()

    garden = get_object_or_404(
        get_user_gardens(request.user),
        garden_code=garden_code
    )

    days = request.GET.get("days", "7")

    if days not in ("1", "7", "30"):
        days = "7"

    cutoff = timezone.now() - timedelta(days=int(days))

    readings = list(
        MoistureLog.objects.filter(
            garden=garden,
            recorded_at__gte=cutoff
        )
        .order_by("recorded_at")
        .values("recorded_at", "moisture")[:9000]
    )

    activities = list(
        ActivityLog.objects.filter(
            garden=garden,
            recorded_at__gte=cutoff
        )
        .order_by("-recorded_at")
        .values("event", "detail", "recorded_at")[:100]
    )

    chart_data = [
        {
            "time": timezone.localtime(
                item["recorded_at"]
            ).strftime("%d %b %H:%M"),
            "moisture": item["moisture"]
        }
        for item in readings
    ]

    activity_data = [
        {
            "event": item["event"],
            "detail": item["detail"],
            "time": timezone.localtime(
                item["recorded_at"]
            ).strftime("%d %b %Y, %H:%M")
        }
        for item in activities
    ]

    sensor_display = get_garden_sensor_display(garden)


    return JsonResponse({
        "success": True,
        "latest_moisture": sensor_display["latest_moisture"],

        "moisture_display": sensor_display["moisture_display"],

        "sensor_status": sensor_display["sensor_status"],

        "reading_count": len(readings),

        "chart_data": chart_data,

        "activities": activity_data,

        "updated_at": timezone.localtime().strftime(
            "%d %b %Y, %H:%M:%S"
        )
    })


# ============================================================
# GARDEN SENSOR DISPLAY STATUS
# ============================================================

def get_garden_sensor_display(garden):

    # No garden selected
    if garden is None:
        return {
            "sensor_status": "disconnected",
            "moisture_display": "No Data",
            "latest_moisture": None,
        }

    # Adjust to match the ESP32's actual reporting frequency.
    ESP32_TIMEOUT_SECONDS = 30

    last_update = garden.last_sensor_update

    esp32_online = (
        last_update is not None
        and last_update >= (
            timezone.now()
            - timedelta(seconds=ESP32_TIMEOUT_SECONDS)
        )
    )

    # STATE 1: ESP32 disconnected
    if not esp32_online:
        return {
            "sensor_status": "disconnected",
            "moisture_display": "No Data",
            "latest_moisture": None,
        }

    # STATE 2: ESP32 online, sensor unavailable
    if (
        not garden.sensor_valid
        or garden.soil_moisture is None
    ):
        return {
            "sensor_status": "no_sensor",
            "moisture_display": "No Sensor Detected",
            "latest_moisture": None,
        }

    # STATE 3: ESP32 online, valid sensor reading
    return {
        "sensor_status": "connected",
        "moisture_display": f"{garden.soil_moisture}%",
        "latest_moisture": garden.soil_moisture,
    }
