from django import forms
from django.core.validators import FileExtensionValidator

from .models import CommunityPhoto, Registration


class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ["name", "email", "phone", "college", "ticket"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone"}),
            "college": forms.TextInput(attrs={"placeholder": "College"}),
        }


class CommunityPhotoForm(forms.ModelForm):
    image = forms.ImageField(
        validators=[FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "webp"])],
        label="Choose a photo",
        widget=forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
    )

    class Meta:
        model = CommunityPhoto
        fields = ["image"]

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 4 * 1024 * 1024:
            raise forms.ValidationError("Photo must be 4 MB or smaller.")
        return image
