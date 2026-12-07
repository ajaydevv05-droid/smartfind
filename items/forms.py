
from django import forms
from .models import Item


class ItemReportForm(forms.ModelForm):

    class Meta:
        model = Item

        fields = [
            'item_name',
            'category',
            'description',
            'color',
            'location',
            'item_date',
            'item_image'
        ]

        widgets = {
            'item_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
            'item_image': forms.ClearableFileInput(
                attrs={'accept': 'image/*'}
            ),
        }

    def __init__(self, *args, **kwargs):
        image_required = kwargs.pop('image_required', False)

        super().__init__(*args, **kwargs)

        self.fields['item_image'].required = image_required


class AdminItemForm(forms.ModelForm):

    class Meta:
        model = Item

        fields = [
            'item_name',
            'category',
            'description',
            'color',
            'location',
            'item_date',
            'item_image',
            'item_type',
            'status'
        ]

        widgets = {
            'item_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
            'item_image': forms.ClearableFileInput(
                attrs={'accept': 'image/*'}
            ),
        }
