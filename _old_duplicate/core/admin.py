from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import Genre, Book, Listing, Community, CommunityMember, CommunityMessage, Exchange, LoginEvent, DirectThread, DirectMessage

User = get_user_model()

admin.site.register(User)
admin.site.register(Genre)
admin.site.register(Book)
admin.site.register(Listing)
admin.site.register(Community)
admin.site.register(CommunityMember)
admin.site.register(CommunityMessage)
admin.site.register(Exchange)
admin.site.register(LoginEvent)
admin.site.register(DirectThread)
admin.site.register(DirectMessage)
