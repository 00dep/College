from django.db import models


class SiteSettings(models.Model):
    """Ekta-i row thakbe. Admin theke fest-er sob text edit korbe."""
    name = models.CharField(max_length=80, default="Ranaghat Government Polytechnic")
    year = models.CharField(max_length=10, default="2026")
    vertical_text = models.CharField(max_length=30, default="Collegefest")
    location = models.CharField(max_length=80, default="Ranaghat")
    dates = models.CharField(max_length=40, default="10 December, 10:00 AM")
    about = models.TextField(default="Our college's biggest cultural and tech fest. A day of music, games, food and friends.")
    about_note = models.CharField(max_length=120, default="You don't want to miss it!")
    days = models.PositiveIntegerField(default=1)
    stages = models.PositiveIntegerField(default=1)
    artists_count = models.PositiveIntegerField(default=33)
    entertainment_intro = models.CharField(max_length=200, default="Techno Fiesta offers you an unforgettable adventure and colorful memories, literally.")
    contact_phone = models.CharField(max_length=20, default="9083835446")
    contact_email = models.EmailField(default="deeproy.space@yahoo.com")
    instagram = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    telegram = models.URLField(blank=True)

    class Meta:
        verbose_name_plural = "Site settings"

    def __str__(self):
        return f"{self.name} {self.year}"


class AboutPhoto(models.Model):
    image = models.ImageField(upload_to="about/", max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]


class CommunityPhoto(models.Model):
    image = models.ImageField(upload_to="gallery/%Y/%m/", max_length=500)
    name = models.CharField(max_length=60, blank=True)
    caption = models.CharField(max_length=240, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "Community photo"
        verbose_name_plural = "Community photos"

    def __str__(self):
        return self.caption or self.name or f"Photo {self.pk}"


class Highlight(models.Model):
    """Paint Fight, Street Food, Lounge Zone... er moto card."""
    title = models.CharField(max_length=60)
    bullets = models.TextField(help_text="Ek line e ekta point")
    image = models.ImageField(upload_to="highlights/", blank=True, max_length=500)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def bullet_list(self):
        return [b.strip() for b in self.bullets.splitlines() if b.strip()]

    def __str__(self):
        return self.title


class Artist(models.Model):
    name = models.CharField(max_length=80)
    day = models.PositiveSmallIntegerField(default=1)
    genre = models.CharField(max_length=60, blank=True)
    image = models.ImageField(upload_to="artists/", blank=True, max_length=500)

    class Meta:
        ordering = ["day", "name"]

    def __str__(self):
        return f"Day {self.day}: {self.name}"


class FAQ(models.Model):
    question = models.CharField(max_length=160)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "FAQ"

    def __str__(self):
        return self.question


class TicketType(models.Model):
    name = models.CharField(max_length=40)
    price = models.PositiveIntegerField(help_text="INR")
    perks = models.CharField(max_length=160, blank=True)

    def __str__(self):
        return f"{self.name} - Rs {self.price}"


class Registration(models.Model):
    name = models.CharField(max_length=80)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    college = models.CharField(max_length=100)
    ticket = models.ForeignKey(TicketType, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.name} ({self.ticket.name})"
