from django import forms
from .models import Car

COLOR_CHOICES = [
    ("red", "Red"),
    ("blue", "Blue"),
]

class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["name", "color"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "color": forms.Select(choices=COLOR_CHOICES, attrs={"class": "form-select"}),
        }

class MoveForm(forms.Form):
    target_id = forms.IntegerField(required=False)