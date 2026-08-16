from django.urls import path, include

auth = [
    path('auth/',
        include(
            (
                'src.apps.users.urls.auth',
                'src.apps.users'
            ),
            namespace='auth'
        ),
    ),
]

users = [
    path('users/',
        include(
            (
                'src.apps.users.urls.user',
                'src.apps.users'
            ),
            namespace='users'
        ),
    ),
]

urlpatterns = auth + users