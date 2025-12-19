from django.contrib.auth.password_validation import (
    UserAttributeSimilarityValidator,
    MinimumLengthValidator,
    CommonPasswordValidator,
    NumericPasswordValidator,
)
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class KZUserAttributeSimilarityValidator(UserAttributeSimilarityValidator):
    def validate(self, password, user=None):
        try:
            super().validate(password, user)
        except ValidationError:
            raise ValidationError(_("Құпия сөз жеке деректеріңізге тым ұқсас болмауы керек."), code="password_too_similar")

    def get_help_text(self):
        return _("Құпия сөз жеке деректеріңізге тым ұқсас болмауы керек.")


class KZMinimumLengthValidator(MinimumLengthValidator):
    def get_help_text(self):
        return _("Құпия сөз кемінде %(min_length)d таңбадан тұруы керек.") % {"min_length": self.min_length}


class KZCommonPasswordValidator(CommonPasswordValidator):
    def validate(self, password, user=None):
        try:
            super().validate(password, user)
        except ValidationError:
            raise ValidationError(_("Құпия сөз тым қарапайым немесе кең таралған болмауы керек."), code="password_too_common")

    def get_help_text(self):
        return _("Құпия сөз тым қарапайым немесе кең таралған болмауы керек.")


class KZNumericPasswordValidator(NumericPasswordValidator):
    def validate(self, password, user=None):
        if password.isdigit():
            raise ValidationError(_("Құпия сөз тек сандардан тұрмауы керек."), code="password_entirely_numeric")

    def get_help_text(self):
        return _("Құпия сөз тек сандардан тұрмауы керек.")
