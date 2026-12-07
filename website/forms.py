# forms.py
from django import forms

class CouponForm(forms.Form):
    code = forms.CharField(widget=forms.TextInput(
        attrs={'class': 'form-control', 'placeholder': 'Promo code'}), 
        max_length=20, required=False)
        
class TransferProofForm(forms.Form):
    transfer_proof = forms.ImageField()