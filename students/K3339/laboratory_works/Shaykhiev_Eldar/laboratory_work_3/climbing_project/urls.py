from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Djoser: регистрация /auth/users/, текущий пользователь /auth/users/me/, токен /auth/token/login/
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.authtoken')),
    path('api/', include('climbing.urls')),
]
