from django import forms
from django.forms import inlineformset_factory
from .models import Card, PrimaryRef, SecondaryRef, CardLink


class CardEditForm(forms.ModelForm):
    class Meta:
        model = Card
        fields = [
            'headword', 'headword_hk', 'headword_note',
            'transcription', 'language', 'card_type', 'handwritten_by',
            'image_front', 'image_back',
            'source_pdf', 'source_pdf_page',
            'keywords', 'notes', 'is_public',
        ]
        widgets = {
            'transcription': forms.Textarea(attrs={'rows': 6, 'class': 'font-serif'}),
            'headword_note': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


PrimaryRefFormSet = inlineformset_factory(
    Card, PrimaryRef,
    fields=['work', 'vol', 'chap', 'verse', 'order'],
    extra=1, can_delete=True,
)

SecondaryRefFormSet = inlineformset_factory(
    Card, SecondaryRef,
    fields=['author', 'year', 'title', 'journal', 'vol', 'pages', 'order'],
    extra=1, can_delete=True,
)


class CardLinkForm(forms.ModelForm):
    class Meta:
        model = CardLink
        fields = ['to_card', 'link_type', 'note']
        widgets = {
            'note': forms.Textarea(attrs={'rows': 2}),
        }
