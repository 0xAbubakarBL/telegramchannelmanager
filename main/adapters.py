from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from users.models import CustomUser

class UsernameSocialAccountAdapter(DefaultSocialAccountAdapter):

    def pre_social_login(self, request, sociallogin):
        if sociallogin.is_existing:
            return
        
        try:
            existing_user = CustomUser.objects.get(username__iexact=sociallogin.user)
            sociallogin.connect(request, existing_user)
        except:
            return
            
