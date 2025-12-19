from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.shortcuts import redirect
from django.utils.translation import get_language_from_request
from core import views as core_views


def root_redirect(request):
    lang = get_language_from_request(request, check_path=False) or "ru"
    return redirect(f"/{lang}/")


urlpatterns = [
    path("", root_redirect),
    path("i18n/", include("django.conf.urls.i18n")),

    # ✅ ВАЖНО: allauth/OAuth БЕЗ языковых префиксов
    path("accounts/", include("allauth.urls")),
]

urlpatterns += i18n_patterns(
    path("admin/", admin.site.urls),

    path("", core_views.home, name="home"),
    path("search/", core_views.search, name="search"),
    path("profile/", core_views.profile, name="profile"),
    path("profile/complete/", core_views.complete_profile, name="complete_profile"),

    path("market/", core_views.listing_list, name="listing_list"),
    path("market/new/", core_views.listing_create, name="listing_create"),
    path("market/<int:pk>/", core_views.listing_detail, name="listing_detail"),

    path("users/", core_views.user_list, name="user_list"),
    path("chats/", core_views.chat_list, name="chat_list"),

    path("dm/", core_views.direct_list, name="direct_list"),
    path("dm/start/<int:user_id>/", core_views.direct_start, name="direct_start"),
    path("dm/<int:pk>/", core_views.direct_chat, name="direct_chat"),

    path("genres/", core_views.genre_select, name="genre_select"),

    path("communities/", core_views.community_list, name="community_list"),
    path("communities/new/", core_views.community_create, name="community_create"),
    path("communities/<int:pk>/", core_views.community_detail, name="community_detail"),
    path("communities/<int:pk>/join/", core_views.community_join, name="community_join"),
    path("communities/<int:pk>/chat/", core_views.community_chat, name="community_chat"),

    path("exchanges/", core_views.exchange_inbox, name="exchange_inbox"),
    path("market/<int:pk>/request/", core_views.exchange_request, name="exchange_request"),
    path("exchanges/<int:exchange_id>/update/<str:status>/", core_views.exchange_update, name="exchange_update"),

    prefix_default_language=True,
)

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
