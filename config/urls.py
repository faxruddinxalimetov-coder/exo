from django.contrib import admin
from django.urls import path, include
from .docs import docs_urlpatterns

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('src.routers.v1'), name='router'),
] + docs_urlpatterns
