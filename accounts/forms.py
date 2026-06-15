from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class StyledFormMixin:
    """Adds the shared input CSS class to every visible field."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-input').strip()


class LoginForm(StyledFormMixin, AuthenticationForm):
    username = forms.CharField(
        label='Email or Username',
        widget=forms.TextInput(attrs={'placeholder': 'admin@wddss.com', 'autofocus': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••••'})
    )


class RegisterForm(StyledFormMixin, UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(
        attrs={'placeholder': 'you@example.com'}))
    first_name = forms.CharField(required=True, label='First Name',
        widget=forms.TextInput(attrs={'placeholder': 'Juan'}))
    last_name = forms.CharField(required=True, label='Last Name',
        widget=forms.TextInput(attrs={'placeholder': 'Dela Cruz'}))
    department = forms.CharField(required=False, label='Department',
        widget=forms.TextInput(attrs={'placeholder': 'e.g. NDRRMC Operations'}))
    phone = forms.CharField(required=False, label='Phone Number',
        widget=forms.TextInput(attrs={'placeholder': '+63 9XX XXX XXXX'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email',
                  'department', 'phone', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'juandelacruz'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.department = self.cleaned_data.get('department')
        user.phone = self.cleaned_data.get('phone')
        user.role = 'viewer'       # default role for self-registration
        user.status = 'active'
        if commit:
            user.save()
        return user


class ProfileForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'department', 'phone']
