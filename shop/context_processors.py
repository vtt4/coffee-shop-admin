def user_role(request):
    is_admin = False
    if request.user.is_authenticated:
        is_admin = request.user.is_superuser or request.user.is_staff
    return {
        'is_admin': is_admin,
        'user_is_authenticated': request.user.is_authenticated,
        'username': request.user.username if request.user.is_authenticated else ''
    }
