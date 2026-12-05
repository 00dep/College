from django.contrib import admin
from .models import SiteSettings, AboutPhoto, Highlight, Artist, CommunityPhoto, FAQ, TicketType, Registration

admin.site.register([SiteSettings, AboutPhoto, CommunityPhoto, Highlight, FAQ, TicketType])


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ("name", "day", "genre")
    list_filter = ("day",)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "college", "ticket", "created")
    list_filter = ("ticket",)
    search_fields = ("name", "email", "college")
