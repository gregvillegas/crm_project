from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_create, name='customer_create'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/edit/', views.customer_edit, name='customer_edit'),
    path('customers/<int:pk>/transfer/', views.customer_transfer, name='customer_transfer'),
    path('my-customers/', views.my_customers, name='my_customers'),
    path('import/', views.import_customers, name='import_customers'),
    path('transfers/', views.transfer_history, name='transfer_history'),
]
