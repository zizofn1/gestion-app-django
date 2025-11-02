# Fichier: gestion/urls.py (v4.3)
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
    # 🟢 ISLA7 (v4.3): 7yedt l-link l-qdim dial l-PDF dial l-Client
    path('analysis/', views.analysis_view, name='analysis'),
    path('deliveries/', views.delivery_list_view, name='delivery-list'),
    path('settings/', views.settings_view, name='settings'),
    
    path('analysis/pdf/', views.download_analysis_report, name='analysis-pdf'),
]