from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.decorators import login_required

def admin_required(view_func):
    decorated_func = login_required(user_passes_test(
        lambda u: u.is_superuser or u.is_staff,
        login_url='/login/'
    )(view_func))
    return decorated_func
