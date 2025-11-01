# Fichier: gestion/urls.py (v3.2)
from django.urls import path
from . import views 

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('clients/', views.client_list_view, name='client-list'),
    path('transactions/', views.transaction_list_view, name='transaction-list'),
    path('expenses/', views.expense_list_view, name='expense-list'),
    path('entrances/', views.entrance_list_view, name='entrance-list'),
    path('history/', views.history_clients_list_view, name='history-list'),
    path('history/<int:client_id>/', views.client_history_detail_view, name='client-history-detail'),
    path('analysis/', views.analysis_view, name='analysis'),
    path('deliveries/', views.delivery_list_view, name='delivery-list'),
    path('settings/', views.settings_view, name='settings'),
    
    # 🟢 JDIID (v3.2): L-Link l-jdid l-l-PDF
    path('history/<int:client_id>/pdf/', views.generate_pdf_statement, name='generate-pdf'),
]