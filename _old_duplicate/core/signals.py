from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .models import LoginEvent

@receiver(user_logged_in)
def record_login(sender, user, request, **kwargs):
    # фиксируем время входа отдельной записью
    LoginEvent.objects.create(user=user)
