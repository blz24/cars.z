from django import forms


class BuyCarForm(forms.Form):
    phone = forms.CharField(
        label='M-Pesa Phone Number',
        max_length=20,
        required=True,
        help_text='Use format like 2547XXXXXXXX (include country code).',
    )


class BuySparePartForm(forms.Form):
    phone = forms.CharField(
        label='M-Pesa Phone Number',
        max_length=20,
        required=True,
        help_text='Use format like 2547XXXXXXXX (include country code).',
    )
    quantity = forms.IntegerField(
        min_value=1,
        required=True,
        initial=1,
        help_text='Quantity to purchase.',
    )


class CheckoutCartForm(forms.Form):
    phone = forms.CharField(
        label='M-Pesa Phone Number',
        max_length=20,
        required=True,
        help_text='Use format like 2547XXXXXXXX (include country code).',
    )

