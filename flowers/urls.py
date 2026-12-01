from django.urls import path
from . import views

urlpatterns = [
    path('shop/', views.shop, name='shop'),
    path('pots/', views.fibreglass_pots, name='fibreglass_pots'),
    path('bouquets/', views.flower_bouquets, name='flower_bouquets'),
    path('plants/', views.potted_plants, name='potted_plants'),
    path('search/', views.search_flowers, name='search_flowers'),
    path('bestsellers/', views.bestsellers, name='bestsellers'),
    path('seasonal/', views.seasonal, name='seasonal'),
    path('new/', views.new_flowers, name='new_flowers'),
    path('<int:id>/', views.flower_detail, name='flower_detail'),
]
