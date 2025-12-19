from django.shortcuts import redirect
from django.urls import reverse

class ProfileCompletionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            complete_url = reverse("complete_profile")
            allowed_prefixes = (
                complete_url,
                reverse("account_logout"),
                "/accounts/",  # allauth
                "/admin/",
                "/static/",
                "/media/",
            )
            path = request.path
            if not path.startswith(allowed_prefixes):
                # профиль считаем полным, если есть город и дата рождения
                if not user.city or not user.birthday:
                    return redirect("complete_profile")
        return self.get_response(request)
