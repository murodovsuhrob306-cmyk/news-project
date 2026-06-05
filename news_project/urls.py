from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

import news_app

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include('news_app.url')),
    path('account/', include('accounts.url')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
