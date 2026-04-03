from django import forms

class MessageForm(forms.Form):
    text = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter text to analyze for spam...'}), label='Text to Analyze')