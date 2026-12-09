from django import forms
from django.conf import settings

from .models import Post
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Email', required=True)

    class Meta(UserCreationForm.Meta):
        fields = ['username', 'email']


class PostForm(forms.ModelForm):

    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 5:
            raise forms.ValidationError('Заголовок должен быть не короче 5 символов.')
        return title
    
    class Meta:
        model = Post
        fields = ['title', 'text', 'category', 'tags']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 8}),
        }
