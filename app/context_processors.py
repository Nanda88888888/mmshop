from .models import ProfileModel

def my_profile_processor(request):
    if request.user.is_authenticated:
        return {'my_profile':ProfileModel.objects.filter(owner=request.user).first()}
    return {}