from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Google Email (Gmail)")
    phone = forms.CharField(max_length=20, required=True, label="Telefon (+998...)")
    role = forms.ChoiceField(choices=[('customer', 'Xaridor'), ('vendor', 'Sotuvchi')], label="Hisob turi")
    city = forms.CharField(max_length=100, required=True, initial="Toshkent", label="Shahar")

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'phone', 'role', 'city')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control rounded-3'
