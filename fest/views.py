from datetime import datetime
from zoneinfo import ZoneInfo

from django.contrib import messages
from django.conf import settings
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import CommunityPhotoForm, RegistrationForm
from .models import AboutPhoto, Artist, CommunityPhoto, FAQ, Highlight, SiteSettings, TicketType

PHOTO_UPLOADS_OPEN_AT = datetime(2026, 12, 10, 10, 0, tzinfo=ZoneInfo("Asia/Kolkata"))


def home(request):
    can_upload_photos = settings.PHOTO_UPLOADS_OPEN or timezone.now() >= PHOTO_UPLOADS_OPEN_AT
    photo_form = CommunityPhotoForm()

    if request.method == "POST":
        if request.POST.get("action") == "upload_photo":
            if not can_upload_photos:
                messages.error(request, "Photo uploads will open after the fest.")
                return redirect("/#memories")

            photo_form = CommunityPhotoForm(request.POST, request.FILES)
            if photo_form.is_valid():
                photo_form.save()
                messages.success(request, "Your photo is now in the gallery!")
                return redirect("/#memories")
            messages.error(request, "Please choose a valid image no larger than 4 MB.")
        else:
            form = RegistrationForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "You're registered! We'll email you the ticket details.")
                return redirect("/#faq")
            messages.error(request, "Please fix the highlighted fields and submit again.")

    artists_by_day = {}
    for a in Artist.objects.all():
        artists_by_day.setdefault(a.day, []).append(a)

    return render(request, "fest/home.html", {
        "s": SiteSettings.objects.first() or SiteSettings(),
        "photos": AboutPhoto.objects.all()[:4],
        "highlights": Highlight.objects.all(),
        "artists_by_day": sorted(artists_by_day.items()),
        "faqs": FAQ.objects.all(),
        "tickets": TicketType.objects.all(),
        "photo_form": photo_form,
        "community_photos": Paginator(CommunityPhoto.objects.all(), 24).get_page(
            request.GET.get("photos")
        ),
        "can_upload_photos": can_upload_photos,
    })
