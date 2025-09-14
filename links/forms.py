from django import forms

class ShortenForm(forms.Form):
    original_url = forms.URLField(label="Long URL", widget=forms.URLInput(attrs={
        "class":"form-control","placeholder":"https://example.com/very/long/link"
    }))
    custom_alias = forms.CharField(label="Custom alias (optional)", max_length=16, required=False,
        widget=forms.TextInput(attrs={"class":"form-control","placeholder":"my-alias"}))
    expires_days = forms.IntegerField(label="Expire after (days, optional)", required=False, min_value=1, max_value=365,
        widget=forms.NumberInput(attrs={"class":"form-control","placeholder":"e.g., 7"}))
    password = forms.CharField(label="Protect with password (optional)", required=False, strip=False,
        widget=forms.PasswordInput(attrs={"class":"form-control","placeholder":"••••••••"}))

class PasswordForm(forms.Form):
    password = forms.CharField(label="Enter link password", strip=False, widget=forms.PasswordInput(attrs={
        "class":"form-control","placeholder":"••••••••"
    }))
