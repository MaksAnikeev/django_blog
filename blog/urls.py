from django.urls import path

from .views import index_page

app_name = "blog"

urlpatterns = [
    path('', index_page, name='index')
    # path('', index_page, name="index_page")
]
