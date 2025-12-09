from django import forms

class LoginForm(forms.Form):
    username = forms.CharField(label="Username")
    password = forms.CharField(label="Password")

class RegisterForm(forms.Form):
    username = forms.CharField(label="Username")
    password = forms.CharField(label="Password")

class AddToBasketForm(forms.Form):
    quantity = forms.IntegerField(label="Amount")

class UpdateBasketForm(forms.Form):
    product_id = forms.IntegerField()
    quantity = forms.IntegerField(label="Amount")
