import re

from django import forms

from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["customer_name", "phone", "email", "address", "postcode", "notes"]
        labels = {
            "customer_name": "Name",
            "email": "Email (optional)",
            "notes": "Anything we should know? (optional)",
        }
        widgets = {
            "phone": forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
            "customer_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "address": forms.TextInput(attrs={"autocomplete": "street-address"}),
            "postcode": forms.TextInput(attrs={"autocomplete": "postal-code"}),
            "notes": forms.TextInput(attrs={"placeholder": "e.g. no onions, ring the top bell"}),
        }
        error_messages = {
            "customer_name": {"required": "Enter your name so we know whose order it is."},
            "phone": {"required": "Enter a phone number so we can call if there's a problem."},
            "address": {"required": "Enter the address we should deliver to."},
            "postcode": {"required": "Enter your postcode."},
        }

    def __init__(self, *args, order_type="collection", **kwargs):
        kwargs.setdefault("label_suffix", "")  # "Name" instead of "Name:"
        super().__init__(*args, **kwargs)
        if order_type == "delivery":
            self.fields["address"].required = True
            self.fields["postcode"].required = True
        else:
            # Collection orders don't need an address, so hide those fields
            del self.fields["address"]
            del self.fields["postcode"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        digits = re.sub(r"\D", "", phone)
        if len(digits) < 10:
            raise forms.ValidationError("Enter a phone number with at least 10 digits.")
        return phone

    def clean_postcode(self):
        return self.cleaned_data["postcode"].upper().strip()
