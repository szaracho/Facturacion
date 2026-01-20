from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Usuario, BaseDeDatos

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Usuario'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Contraseña'
        })
    )


class SeleccionBaseForm(forms.Form):
    base_de_datos = forms.ModelChoiceField(
        queryset=BaseDeDatos.objects.none(),
        widget=forms.RadioSelect(attrs={
            'class': 'hidden peer'
        }),
        empty_label=None
    )

    def __init__(self, usuario, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['base_de_datos'].queryset = usuario.get_bases_activas()