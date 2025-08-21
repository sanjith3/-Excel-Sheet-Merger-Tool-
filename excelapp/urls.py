from django.urls import path
from .views import index, merge_files

urlpatterns = [
    path('', index, name='index'),
    path('merge/', merge_files, name='merge_files'),
]
