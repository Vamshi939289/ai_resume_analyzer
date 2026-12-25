from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User


class EmailOrUsernameAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Email Address"
        self.fields["username"].widget.attrs.update({
            "placeholder": "Email Address",
            "autocomplete": "username",
        })

    def clean(self):
        identifier = self.cleaned_data.get("username")
        if identifier and "@" in identifier:
            matches = list(
                get_user_model()._default_manager.filter(email__iexact=identifier)
                .values_list("username", flat=True)[:2]
            )
            if len(matches) == 1:
                self.cleaned_data["username"] = matches[0]
        return super().clean()


class RegisterForm(UserCreationForm):
    # Administrators are created only via createsuperuser / admin panel.
    ROLE_CHOICES = [(User.Role.JOB_SEEKER, "Job Seeker"), (User.Role.RECRUITER, "Recruiter")]
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "role", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs["class"] = "form-select" if isinstance(f.widget, forms.Select) else "form-control"
