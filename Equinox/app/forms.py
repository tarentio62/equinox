"""
Definition of forms.
"""

from django import forms
from django.utils.translation import ugettext_lazy as _
from django.contrib.auth import authenticate, login, logout

class AuthentificationFormulaire(forms.Form):

    def clean(self):
        cleaned_data = super(AuthentificationFormulaire, self).clean()
        utilisateur = cleaned_data.get('utilisateur')
        motDePasse = cleaned_data.get('motDePasse')

        user = authenticate(username=utilisateur, password=motDePasse)
        if user is not None:
            if user.is_active: 
                self.user = user
            else:
                raise forms.ValidationError("Votre comtpe est desactivé.")                    
        else:
            raise forms.ValidationError("Votre nom d'utilisateour ou votre mot de passe est incorrect.")

        return cleaned_data  # N'oublions pas de renvoyer les données si tout est OK

    utilisateur = forms.CharField(label=_("Adresse mail"),
                               max_length=254,
                               widget=forms.TextInput({
                                   'class': 'form-control',
                                   'placeholder': 'Adresse mail',
                                   'required': 'required'}))
    motDePasse = forms.CharField(label=_("Mot de passe"),
                               widget=forms.PasswordInput({
                                   'class': 'form-control',
                                   'placeholder':'Mot de passe'}))
    user = None

