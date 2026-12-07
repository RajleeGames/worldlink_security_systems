from django import forms


class WarrantyLookupForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.website_language import localize_form
        localize_form(self)

    code = forms.UUIDField(label="Warranty code", widget=forms.TextInput(attrs={"placeholder": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "autocomplete": "off", "spellcheck": "false", "maxlength": 36}))


class CCTVPlannerForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from core.website_language import localize_form
        localize_form(self)

    cameras = forms.IntegerField(label="Number of cameras", min_value=1, max_value=256, initial=4)
    bitrate = forms.DecimalField(label="Average bitrate per camera (Mbps)", min_value=0.1, max_value=100, max_digits=5, decimal_places=2, initial=2)
    hours = forms.DecimalField(label="Recording hours per day", min_value=0.5, max_value=24, max_digits=4, decimal_places=1, initial=24)
    days = forms.IntegerField(label="Recording retention (days)", min_value=1, max_value=365, initial=30)
