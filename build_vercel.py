import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command


def main():
    call_command("migrate", interactive=False)

    username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
    email = os.environ.get("DJANGO_SUPERUSER_EMAIL")
    password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
    if not any((username, email, password)):
        return
    if not all((username, email, password)):
        raise ImproperlyConfigured(
            "Set DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_EMAIL, and "
            "DJANGO_SUPERUSER_PASSWORD together."
        )

    user_model = get_user_model()
    username_field = user_model.USERNAME_FIELD
    manager = user_model._default_manager
    if not manager.filter(**{username_field: username}).exists():
        manager.create_superuser(
            **{
                username_field: username,
                "email": email,
                "password": password,
            }
        )


if __name__ == "__main__":
    main()
