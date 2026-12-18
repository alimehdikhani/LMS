from django import forms


class userform(forms.Form):
    email = forms.EmailField(label="ایمیل")
