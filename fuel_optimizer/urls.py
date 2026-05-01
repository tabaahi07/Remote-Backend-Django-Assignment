from django.contrib import admin
from django.urls import path, include # Make sure 'include' is here!

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')), # This tells Django to look inside the api folder
]