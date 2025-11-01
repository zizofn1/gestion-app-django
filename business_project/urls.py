# Fichier: business_project/urls.py (v2.2 - L-ISLA7)
from django.contrib import admin
from django.urls import path, include # 🟢 JDIID: ZEDT 'include'

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 🟢 JDIID: Ayi lien makibdach b 'admin/', sift l-l-fichier 'gestion.urls'
    path('', include('gestion.urls')), 
]