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
# ============================================================

@login_required
def edit_garden(
    request,
    garden_id
):

    garden = get_object_or_404(
        Garden,
        id=garden_id,
        owner=request.user
    )

    if request.method == "POST":

        garden.name = (
            request.POST
            .get(
                "garden_name",
                garden.name
            )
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
        # IRRIGATION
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
        # FERTILISATION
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

        return redirect(
            "home"
        )

    return render(
        request,
        "app/general/edit_garden.html",
        {
            "garden": garden,
        }
    )


# ============================================================
# DELETE GARDEN
# ============================================================

@login_required
@require_POST
def delete_garden(
    request,
    garden_id
):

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

    return redirect(
        "home"
    )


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
    # GARDENS OWNED BY THIS USER
    # --------------------------------------------------------

    owned_gardens = (
        Garden.objects.filter(
            owner=request.user
        )
        .select_related(
            "owner"
        )
    )

    # --------------------------------------------------------
    # CO-HOSTS ADDED TO GARDENS OWNED BY THIS USER
    #
    # This is for the OWNER profile.
    # Example:
    # Aniq owns Grape Garden
    # Dad is his co-host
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
    # GARDENS WHERE THIS USER IS A CO-HOST
    #
    # This is for the CO-HOST profile.
    # Example:
    # Dad logs in and sees:
    # Grape Garden
    # Role: Co-Host
    # Owner: Aniq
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
# ============================================================

@login_required
@require_POST
def set_control_mode(
    request,
    garden_code
):

    garden = get_object_or_404(
        get_user_gardens(
            request.user
        ),
        garden_code=garden_code
    )

    try:

        data = json.loads(
            request.body
        )

    except json.JSONDecodeError:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON."
            },
            status=400
        )

    mode = (
        data.get(
            "mode",
            ""
        )
        .upper()
    )

    if mode not in [
        "AUTO",
        "MANUAL"
    ]:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid mode."
            },
            status=400
        )

    garden.control_mode = mode

    # When switching back to AUTO,
    # clear any manual ON command.

    if mode == "AUTO":

        garden.manual_irrigation = False

    garden.save(
        update_fields=[
            "control_mode",
            "manual_irrigation",
            "updated_at",
        ]
    )

    return JsonResponse(
        {
            "success": True,
            "mode": garden.control_mode,
        }
    )


# ============================================================
# MANUAL IRRIGATION
# ============================================================

@login_required
@require_POST
def manual_irrigation(
    request,
    garden_code
):

    garden = get_object_or_404(
        get_user_gardens(
            request.user
        ),
        garden_code=garden_code
    )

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

    try:

        data = json.loads(
            request.body
        )

    except json.JSONDecodeError:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON."
            },
            status=400
        )

    command = data.get(
        "on"
    )

    if not isinstance(
        command,
        bool
    ):

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid irrigation command."
            },
            status=400
        )

    garden.manual_irrigation = command

    garden.save(
        update_fields=[
            "manual_irrigation",
            "updated_at",
        ]
    )

    return JsonResponse(
        {
            "success": True,
            "manual_irrigation": (
                garden.manual_irrigation
            ),
        }
    )


# ============================================================
# PWA LIVE GARDEN STATUS
# ============================================================

@login_required
@require_GET
def garden_status(
    request,
    garden_code
):

    garden = get_object_or_404(
        get_user_gardens(
            request.user
        ),
        garden_code=garden_code
    )

    return JsonResponse(
        {
            "success": True,

            "garden_code":
                garden.garden_code,

            "garden_name":
                garden.name,

            "sensor_valid":
                garden.sensor_valid,

            "soil_moisture":
                garden.soil_moisture,

            "raw_moisture":
                garden.raw_moisture,

            "mode":
                garden.control_mode,

            "irrigation_status":
                garden.irrigation_status,

            "fertiliser_status":
                garden.fertiliser_status,

            "hardware_connected":
                garden.hardware_connected,

            # Fertilisation schedule information
            "fertiliser_date": (
                garden.fertiliser_date.isoformat()
                if garden.fertiliser_date
                else None
            ),

            "fertiliser_time": (
                garden.fertiliser_time.strftime("%H:%M")
                if garden.fertiliser_time
                else None
            ),

            "fertiliser_frequency":
                garden.fertiliser_frequency,

            "fertiliser_frequency_display":
                garden.get_fertiliser_frequency_display(),
        }
    )


# ============================================================
# AUTOMATIC SCHEDULING HELPERS
# ============================================================

def make_local_datetime(
    date_value,
    time_value
):
    """
    Combine database date and time into a
    timezone-aware datetime.
    """

    if not date_value or not time_value:

        return None

    combined = datetime.combine(
        date_value,
        time_value
    )

    if timezone.is_naive(
        combined
    ):

        combined = timezone.make_aware(
            combined,
            timezone.get_current_timezone()
        )

    return combined


# ============================================================
# ADD MONTHS SAFELY
# ============================================================

def add_months(
    date_value,
    months
):
    """
    Add months while keeping the date valid.

    Example:
    31 January + 1 month
    becomes the final valid day of February.
    """

    month_index = (
        date_value.month
        - 1
        + months
    )

    year = (
        date_value.year
        +
        month_index // 12
    )

    month = (
        month_index % 12
        +
        1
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

def get_irrigation_days(
    frequency
):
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

def get_fertiliser_months(
    frequency
):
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

def check_irrigation_schedule(
    garden
):
    """
    Check whether scheduled irrigation should start.

    When this returns True, the ESP32 starts the
    scheduled irrigation timer.

    ESP32 run duration:
    60 seconds.

    Soil moisture irrigation remains independent.
    """

    # --------------------------------------------------------
    # NO IRRIGATION TIME
    # --------------------------------------------------------

    if not garden.irrigation_time:

        return False

    now = timezone.localtime()

    # --------------------------------------------------------
    # GET FREQUENCY
    # --------------------------------------------------------

    interval_days = get_irrigation_days(
        garden.irrigation_frequency
    )

    # --------------------------------------------------------
    # GARDEN CREATION DATE IS THE IRRIGATION ANCHOR
    # --------------------------------------------------------

    created_local = timezone.localtime(
        garden.created_at
    )

    anchor_date = (
        created_local.date()
    )

    # --------------------------------------------------------
    # HOW MANY DAYS SINCE THE GARDEN WAS CREATED?
    # --------------------------------------------------------

    days_since_anchor = (
        now.date()
        -
        anchor_date
    ).days

    if days_since_anchor < 0:

        return False

    # --------------------------------------------------------
    # FIND THE MOST RECENT VALID IRRIGATION DATE
    # --------------------------------------------------------

    completed_intervals = (
        days_since_anchor
        //
        interval_days
    )

    scheduled_date = (
        anchor_date
        +
        timedelta(
            days=(
                completed_intervals
                *
                interval_days
            )
        )
    )

    # --------------------------------------------------------
    # COMBINE DATE + SET TIME
    # --------------------------------------------------------

    scheduled_datetime = (
        make_local_datetime(
            scheduled_date,
            garden.irrigation_time
        )
    )

    if not scheduled_datetime:

        return False

    # --------------------------------------------------------
    # SCHEDULE TIME HAS NOT ARRIVED YET
    # --------------------------------------------------------

    if now < scheduled_datetime:

        return False

    # --------------------------------------------------------
    # ALREADY TRIGGERED THIS EVENT?
    # --------------------------------------------------------

    if garden.last_irrigation_run:

        last_run = timezone.localtime(
            garden.last_irrigation_run
        )

        if last_run >= scheduled_datetime:

            return False

    # --------------------------------------------------------
    # NEW SCHEDULED IRRIGATION EVENT
    # --------------------------------------------------------

    garden.last_irrigation_run = (
        now
    )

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

def check_fertiliser_schedule(
    garden
):
    """
    Check the fertilisation date, time and frequency.

    When a new fertilisation event becomes due,
    fertiliser_trigger_id is increased.

    The ESP32 detects the changed ID and runs the
    fertiliser pump for 30 seconds.
    """

    # --------------------------------------------------------
    # DATE REQUIRED
    # --------------------------------------------------------

    if not garden.fertiliser_date:

        return False

    # --------------------------------------------------------
    # TIME REQUIRED
    # --------------------------------------------------------

    if not garden.fertiliser_time:

        return False

    now = timezone.localtime()

    # --------------------------------------------------------
    # FREQUENCY
    # --------------------------------------------------------

    interval_months = (
        get_fertiliser_months(
            garden.fertiliser_frequency
        )
    )

    # --------------------------------------------------------
    # ORIGINAL USER-SELECTED DATE
    # --------------------------------------------------------

    scheduled_date = (
        garden.fertiliser_date
    )

    # --------------------------------------------------------
    # START DATE HAS NOT ARRIVED
    # --------------------------------------------------------

    if scheduled_date > now.date():

        return False

    # --------------------------------------------------------
    # FIND MOST RECENT VALID FERTILISATION DATE
    #
    # Example:
    #
    # Starting:
    # 15 October 2026
    #
    # Frequency:
    # 3 months
    #
    # Schedule:
    # 15 Oct 2026
    # 15 Jan 2027
    # 15 Apr 2027
    # 15 Jul 2027
    # --------------------------------------------------------

    while True:

        next_date = add_months(
            scheduled_date,
            interval_months
        )

        if next_date > now.date():

            break

        scheduled_date = (
            next_date
        )

    # --------------------------------------------------------
    # COMBINE DATE + TIME
    # --------------------------------------------------------

    scheduled_datetime = (
        make_local_datetime(
            scheduled_date,
            garden.fertiliser_time
        )
    )

    if not scheduled_datetime:

        return False

    # --------------------------------------------------------
    # NOT TIME YET
    # --------------------------------------------------------

    if now < scheduled_datetime:

        return False

    # --------------------------------------------------------
    # ALREADY TRIGGERED?
    # --------------------------------------------------------

    if garden.last_fertiliser_run:

        last_run = timezone.localtime(
            garden.last_fertiliser_run
        )

        if last_run >= scheduled_datetime:

            return False

    # --------------------------------------------------------
    # NEW FERTILISATION EVENT
    # --------------------------------------------------------

    garden.fertiliser_trigger_id += 1

    garden.last_fertiliser_run = (
        now
    )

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
#
# ESP32 CALLS:
#
# GET:
# /api/esp32/control/?garden_code=GARDEN001
#
# ============================================================

@csrf_exempt
@require_GET
def esp32_control(
    request
):

    # --------------------------------------------------------
    # GET GARDEN CODE
    # --------------------------------------------------------

    garden_code = (
        request.GET
        .get(
            "garden_code",
            ""
        )
        .strip()
        .upper()
    )

    # --------------------------------------------------------
    # GARDEN CODE REQUIRED
    # --------------------------------------------------------

    if not garden_code:

        return JsonResponse(
            {
                "error":
                    "garden_code is required"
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
                "error":
                    "Garden not found"
            },
            status=404
        )

    # ========================================================
    # AUTOMATIC IRRIGATION SCHEDULE
    # ========================================================

    irrigation_due = False

    # Scheduled irrigation is only triggered
    # while irrigation mode is AUTO.

    if garden.control_mode == "AUTO":

        irrigation_due = (
            check_irrigation_schedule(
                garden
            )
        )

    # ========================================================
    # AUTOMATIC FERTILISATION
    #
    # Fertilisation is always automatic.
    # Changing irrigation to MANUAL does NOT disable
    # the fertilisation schedule.
    # ========================================================

    check_fertiliser_schedule(
        garden
    )

    # --------------------------------------------------------
    # REFRESH DATABASE VALUES
    #
    # fertiliser_trigger_id may have changed.
    # --------------------------------------------------------

    garden.refresh_from_db()

    # ========================================================
    # SEND CONTROL DATA TO ESP32
    # ========================================================

    return JsonResponse(
        {
            "garden_code":
                garden.garden_code,

            "mode":
                garden.control_mode,

            "manual_irrigation":
                garden.manual_irrigation,

            # This becomes True for the request that
            # discovers a new irrigation schedule.
            #
            # ESP32 starts its 60-second timer.
            "irrigation_schedule_due":
                irrigation_due,

            # ESP32 watches for a changed ID.
            #
            # Changed ID =
            # run fertiliser for 30 seconds.
            "fertiliser_trigger_id":
                garden.fertiliser_trigger_id,
        }
    )


# ============================================================
# ESP32 STATUS API
#
# ESP32 SENDS:
#
# {
#   "garden_code": "GARDEN001",
#   "sensor_valid": true,
#   "soil_moisture": 57,
#   "raw_moisture": 2100,
#   "irrigation_status": false,
#   "fertiliser_status": false,
#   "mode": "AUTO"
# }
#
# ============================================================

@csrf_exempt
@require_POST
def esp32_status(
    request
):

    try:

        data = json.loads(
            request.body
        )

    except json.JSONDecodeError:

        return JsonResponse(
            {
                "success": False,
                "message": "Invalid JSON."
            },
            status=400
        )

    garden_code = (
        str(
            data.get(
                "garden_code",
                ""
            )
        )
        .strip()
        .upper()
    )

    if not garden_code:

        return JsonResponse(
            {
                "success": False,
                "message": (
                    "garden_code is required."
                ),
            },
            status=400
        )

    try:

        garden = Garden.objects.get(
            garden_code=garden_code
        )

    except Garden.DoesNotExist:

        return JsonResponse(
            {
                "success": False,
                "message": (
                    "Unknown Garden Code."
                ),
            },
            status=404
        )

    # --------------------------------------------------------
    # SENSOR
    # --------------------------------------------------------

    sensor_valid = bool(
        data.get(
            "sensor_valid",
            False
        )
    )

    garden.sensor_valid = (
        sensor_valid
    )

    if sensor_valid:

        moisture = data.get(
            "soil_moisture"
        )

        raw = data.get(
            "raw_moisture"
        )

        if moisture is not None:

            try:

                moisture = int(
                    moisture
                )

                garden.soil_moisture = max(
                    0,
                    min(
                        100,
                        moisture
                    )
                )

            except (
                TypeError,
                ValueError
            ):

                pass

        if raw is not None:

            try:

                garden.raw_moisture = int(
                    raw
                )

            except (
                TypeError,
                ValueError
            ):

                pass

    else:

        garden.soil_moisture = None

        garden.raw_moisture = None

    # --------------------------------------------------------
    # ACTUAL IRRIGATION STATUS
    # --------------------------------------------------------

    garden.irrigation_status = bool(
        data.get(
            "irrigation_status",
            False
        )
    )

    # --------------------------------------------------------
    # ACTUAL FERTILISER STATUS
    # --------------------------------------------------------

    garden.fertiliser_status = bool(
        data.get(
            "fertiliser_status",
            False
        )
    )

    # --------------------------------------------------------
    # HARDWARE CONNECTION
    # --------------------------------------------------------

    garden.hardware_connected = True

    garden.last_sensor_update = (
        timezone.now()
    )

    garden.save()

    return JsonResponse(
        {
            "success": True,
            "message": "Status updated.",
        }
    )


# ============================================================
# CREATE CO-HOST INVITATION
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
# TEMPORARY DATABASE DEBUG
# DELETE THIS AFTER TESTING
# ============================================================

@login_required
def debug_cohosts(request):

    gardens = Garden.objects.all()

    cohosts = GardenCoHost.objects.select_related(
        "garden",
        "user"
    ).all()

    invitations = CoHostInvitation.objects.select_related(
        "garden"
    ).all()

    data = {
        "logged_in_user": {
            "id": request.user.id,
            "email": request.user.email,
            "username": request.user.username,
        },

        "gardens": [
            {
                "id": garden.id,
                "name": garden.name,
                "garden_code": garden.garden_code,
                "owner_id": garden.owner_id,
                "owner_email": garden.owner.email,
            }
            for garden in gardens
        ],

        "cohosts": [
            {
                "id": cohost.id,
                "garden_id": cohost.garden_id,
                "garden_name": cohost.garden.name,
                "garden_code": cohost.garden.garden_code,
                "user_id": cohost.user_id,
                "user_email": cohost.user.email,
            }
            for cohost in cohosts
        ],

        "invitations": [
            {
                "id": invitation.id,
                "garden_id": invitation.garden_id,
                "garden_name": invitation.garden.name,
                "token": str(invitation.token),
                "used": invitation.used,
            }
            for invitation in invitations
        ],
    }

    return JsonResponse(data)