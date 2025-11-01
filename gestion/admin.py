# Fichier: gestion/admin.py (v3.1)

from django.contrib import admin
# 🟢 ZEDT 'AppSettings'
from .models import Client, Transaction, Expense, Entrance, Paiement, Delivery, AppSettings

# ... (ClientAdmin, TransactionAdmin, ExpenseAdmin, EntranceAdmin, PaiementAdmin, DeliveryAdmin bqaw kifma homa) ...
@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('name', 'tel', 'address', 'created_at') 
    search_fields = ('name', 'tel') 

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('client', 'date', 'category', 'amount', 'total_frais', 'profit', 'reste_a_payer')
    search_fields = ('client__name', 'category', 'details')
    list_filter = ('date', 'category') 
    readonly_fields = ('total_frais', 'profit', 'reste_a_payer')
    fieldsets = (
        ("1. Détails Transaction", {'fields': ('client', 'date', 'category', 'details')}),
        ("2. Calcul des Frais (Dakchi li khsserti)", {'fields': ('prix_bois', 'prix_chant', 'frais_livraison', 'accessoires')}),
        ("3. Total & Reste (Dakchi li tba3)", {'fields': ('amount', 'avance')}),
        ("4. Champs Auto (Matqishomch)", {'classes': ('collapse',), 'fields': ('total_frais', 'profit', 'reste_a_payer')}),
    )

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('date', 'category', 'description', 'amount')
    list_filter = ('date', 'category')
    search_fields = ('description', 'category')
    date_hierarchy = 'date' 

@admin.register(Entrance)
class EntranceAdmin(admin.ModelAdmin):
    list_display = ('date', 'source', 'amount')
    list_filter = ('date', 'source')
    search_fields = ('source',)
    date_hierarchy = 'date'

@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ('client', 'date', 'amount', 'notes')
    list_filter = ('date', 'client')
    search_fields = ('client__name', 'notes')
    date_hierarchy = 'date'

@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ('client', 'date', 'duration_days', 'description')
    list_filter = ('date', 'client')
    search_fields = ('client__name', 'description')
    date_hierarchy = 'date'

# -----------------------------------------------
# 🟢 JDIID (v3.1): Onglet l-Paramètres
# -----------------------------------------------
@admin.register(AppSettings)
class AppSettingsAdmin(admin.ModelAdmin):
    # N-7eydo l-iḍafa (Add) 7it bghina ghir wa7ed
    def has_add_permission(self, request):
        return False
    # N-7eydo l-mssi7 (Delete)
    def has_delete_permission(self, request, obj=None):
        return False