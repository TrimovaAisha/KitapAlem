from django import forms
from django.contrib.auth import get_user_model
from allauth.account.forms import SignupForm
from .models import Genre, Book, Listing, Community, CommunityMessage, Exchange, DirectMessage
from .constants import KZ_CITIES
from django.utils.translation import gettext_lazy as _

User = get_user_model()

CITY_CHOICES = [("", _("Выберите город"))] + [(c, c) for c in KZ_CITIES]

CITY_CHOICES = [("", _("Любой город"))] + [(c, c) for c in KZ_CITIES]

class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            classes = widget.attrs.get("class", "").split()
            if isinstance(widget, forms.CheckboxInput):
                add = "checkbox"
            elif isinstance(widget, forms.FileInput):
                add = "file"
            else:
                add = "input"
            if add not in classes:
                classes.append(add)
            widget.attrs["class"] = " ".join([c for c in classes if c]).strip()

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("city", "birthday", "avatar")
        labels = {
    "city": _("Город"),
    "birthday": _("Дата рождения"),
    "avatar": _("Аватар"),}
    def clean_city(self):
        city = (self.cleaned_data.get("city") or "").strip()
        if city and city not in KZ_CITIES:
            raise forms.ValidationError(_("Выберите город из Казахстана."))
        return city

class CustomSignupForm(SignupForm):
    city = forms.ChoiceField(
        choices=[("", _("Қаланы таңдаңыз"))] + [(c, c) for c in KZ_CITIES],
        label=_("Қала"),
        required=False)
    birthday = forms.DateField(
        label=_("Туған күні"),
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}))
    avatar = forms.ImageField(
        label=_("Аватар"),
        required=False)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].label = _("Электрондық пошта")
        self.fields["username"].label = _("Пайдаланушы аты")
        self.fields["password1"].label = _("Құпия сөз")
        self.fields["password2"].label = _("Құпия сөз (қайта)")
        self.fields["email"].widget.attrs["placeholder"] = _("Электрондық пошта")
        self.fields["username"].widget.attrs["placeholder"] = _("Пайдаланушы аты")
        self.fields["password1"].widget.attrs["placeholder"] = _("Құпия сөз")
        self.fields["password2"].widget.attrs["placeholder"] = _("Құпия сөз (қайта)")
    def save(self, request):
        user = super().save(request)
        user.city = self.cleaned_data.get("city")
        user.birthday = self.cleaned_data.get("birthday")
        user.avatar = self.cleaned_data.get("avatar")
        user.save()
        return user

class BookForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "isbn", "description", "cover"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

class ListingForm(forms.ModelForm):
    book_title = forms.CharField(label=_("Название книги"))
    book_author = forms.CharField(label=_("Автор"))
    book_isbn = forms.CharField(label=_("ISBN"), required=False)
    book_description = forms.CharField(
        label=_("Описание книги"),
        widget=forms.Textarea,
        required=False)
    book_cover = forms.ImageField(label=_("Обложка"), required=False)
    class Meta:
        model = Listing
        fields = [
            "city",
            "genre",
            "condition",
            "status",]
        labels = {
            "city": _("Город"),
            "genre": _("Жанр"),
            "condition": _("Состояние"),
            "status": _("Статус"),}
    def save(self, commit=True, owner=None):
        book = Book.objects.create(
            title=self.cleaned_data["book_title"],
            author=self.cleaned_data["book_author"],
            isbn=self.cleaned_data.get("book_isbn", ""),
            description=self.cleaned_data.get("book_description", ""),
            cover=self.cleaned_data.get("book_cover"),)
        listing = super().save(commit=False)
        listing.book = book
        if owner:
            listing.owner = owner
        if commit:
            listing.save()
        return listing

class CommunityForm(StyledFormMixin, forms.ModelForm):
    genre = forms.ModelChoiceField(
        queryset=Genre.objects.all(),
        required=False,
        empty_label=_("Выберите жанр"),
        label=_("Жанр"),)
    class Meta:
        model = Community
        fields = ["name", "genre", "description", "image", "is_private", "rules_text"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "rules_text": forms.Textarea(attrs={"rows": 4}),}
        labels = {
            "name": _("Название"),
            "description": _("Описание"),
            "image": _("Картинка"),
            "is_private": _("Приватное сообщество"),
            "rules_text": _("Правила сообщества"),}

class MessageForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = CommunityMessage
        fields = ["text"]
        labels = {"text": ""}
        widgets = {
            "text": forms.Textarea(attrs={"rows": 2, "placeholder": _("Введите сообщение...")})}
        
class ExchangeRequestForm(StyledFormMixin, forms.ModelForm):
    offered_book = forms.ModelChoiceField(
        queryset=Book.objects.none(),
        required=False,
        empty_label=_(" "),
        help_text=_("Выберите книгу, которую предлагаете взамен (необязательно)"),
        label="",)
    class Meta:
        model = Exchange
        fields = ["offered_book"]
        labels = {"offered_book": ""}
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields["offered_book"].queryset = (
                Book.objects.filter(listings__owner=user).distinct().order_by("-id"))

class DirectMessageForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = DirectMessage
        fields = ["text"]
        labels = {"text": ""}
        widgets = {
            "text": forms.TextInput(attrs={"placeholder": _("Введите сообщение...")})
        }
