# encuestas/forms.py
from django import forms
from .models import Registro

class RegistroForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Choices traducidos SOLO para la vista en inglés
        self.fields["genero"].choices = [
            ("M", "Male"),
            ("F", "Female"),
            ("O", "Other"),
        ]

        self.fields["comuna"].choices = [(i, f"Neighborhood {i}") for i in range(1, 11)]

        self.fields["carrera"].choices = [
            ("MED", "Medicine"),
            ("ING", "Engineering"),
            ("ABO", "Law"),
            ("LIC", "Bachelor's"),
        ]

    class Meta:
        model = Registro
        fields = ["nombre", "email", "edad", "genero", "comuna", "carrera", "comentarios"]

        labels = {
            "nombre": "Name",
            "email": "Email",
            "edad": "Age",
            "genero": "Gender",
            "comuna": "Neighborhood",
            "carrera": "Career",
            "comentarios": "Comments",
        }

        widgets = {
            "nombre": forms.TextInput(attrs={'class': 'form-control form-control-lg'}),
            "email": forms.EmailInput(attrs={'class': 'form-control form-control-lg'}),
            "edad": forms.NumberInput(attrs={'class': 'form-control form-control-lg'}),
            "genero": forms.Select(attrs={'class': 'form-select form-select-lg'}),
            "comuna": forms.Select(attrs={'class': 'form-select form-select-lg'}),
            "carrera": forms.Select(attrs={'class': 'form-select form-select-lg'}),
            "comentarios": forms.Textarea(attrs={'class': 'form-control form-control-lg', 'rows': 4}),
        }
