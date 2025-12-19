from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name="Адрес электронной почты")
    birthday = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    city = models.CharField(max_length=100, blank=True, verbose_name="Город")
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True, verbose_name="Аватар")
    created_at = models.DateTimeField(auto_now_add=True)

class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)          
    name_kk = models.CharField(max_length=100, blank=True)        
    def __str__(self):
        if get_language() == "kk" and self.name_kk:
            return self.name_kk
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(max_length=17, blank=True)
    description = models.TextField(blank=True)
    cover = models.ImageField(upload_to="books/", null=True, blank=True)
    def __str__(self):
        return f"{self.title} — {self.author}"

class Listing(models.Model):
    class Condition(models.TextChoices):
        EXCELLENT = "excellent", _("Отличное")
        GOOD = "good", _("Хорошее")
        FAIR = "fair", _("Удовлетворительное")
    class Status(models.TextChoices):
        AVAILABLE = "available", _("Доступно")
        RESERVED = "reserved", _("Зарезервировано")
        EXCHANGED = "exchanged", _("Обменено")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="listings",
        verbose_name="Владелец")
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="listings",
        verbose_name="Книга")
    genre = models.ForeignKey(
        Genre,
        on_delete=models.PROTECT,
        related_name="listings",
        verbose_name="Жанр")
    city = models.CharField(
    max_length=100,
    blank=True,
    verbose_name="Город")
    condition = models.CharField(
        max_length=20,
        choices=Condition.choices,
        default=Condition.GOOD,
        verbose_name="Состояние")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        verbose_name="Статус")
    text = models.TextField(
        blank=True,
        verbose_name="Описание")
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания")

class Community(models.Model):
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_communities")
    genre = models.ForeignKey(Genre, on_delete=models.PROTECT, null=True, blank=True, related_name="communities")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="communities/", null=True, blank=True)
    is_private = models.BooleanField(default=False)
    rules_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class CommunityMember(models.Model):
    class Role(models.TextChoices):
        MEMBER = "member", _("Участник")
        MODERATOR = "moderator", _("Модератор")
        ADMIN = "admin", _("Администратор")
    community = models.ForeignKey(Community, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="community_memberships")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    joined_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ("community", "user")

class CommunityMessage(models.Model):
    community = models.ForeignKey(Community, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField()
    from_ai = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.text[:50]

class Exchange(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("В ожидании")
        CONFIRMED = "confirmed", _("Подтверждено")
        COMPLETED = "completed", _("Завершено")
        CANCELLED = "cancelled", _("Отменено")
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="exchange_requests")
    from_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sent_exchanges")
    to_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="received_exchanges")
    offered_book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True, blank=True, related_name="offered_in_exchanges")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

class LoginEvent(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="login_events")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]

class DirectThread(models.Model):
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="direct_threads")
    created_at = models.DateTimeField(auto_now_add=True)
    def other_user(self, user):
        return self.participants.exclude(pk=user.pk).first()
    class Meta:
        ordering = ["-created_at"]

class DirectMessage(models.Model):
    thread = models.ForeignKey(DirectThread, related_name="messages", on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    from_ai = models.BooleanField(default=False)
    def __str__(self):
        return self.text[:50]

class FAQEntry(models.Model):
    question = models.CharField(max_length=300, unique=True)
    answer = models.TextField()
    is_active = models.BooleanField(default=True)
    question_key = models.CharField(max_length=320, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.question

class AIQA(models.Model):
    question = models.TextField()
    answer = models.TextField()
    question_key = models.CharField(max_length=400, db_index=True) 
    thread_id = models.IntegerField(db_index=True) 
    asked_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

