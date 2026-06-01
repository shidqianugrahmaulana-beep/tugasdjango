from django.urls import path
from . import views

urlpatterns = [
    path('', views.siswa_list, name='siswa_list'),
    path('tambah/', views.siswa_create, name='siswa_create'),
    path('<int:id>/', views.siswa_detail, name='siswa_detail'),
    path('<int:id>/ganti/', views.siswa_update, name='siswa_update'),
    path('siswa/buang/<int:id>/', views.buang_siswa, name='buang_siswa'),
]