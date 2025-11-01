# Fichier: gestion/views.py (v4.0 - Isla7 l-PDF)
from django.shortcuts import render, get_object_or_404, redirect
from .models import Transaction, Expense, Entrance, Paiement, Client, Delivery, AppSettings
from datetime import datetime, timedelta
from django.db import models 
from django.db.models import Sum, F
from django.contrib import messages
from django.http import HttpResponse
import io, base64

import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import matplotlib.patches as mpatches 
from matplotlib import cm 

from pdf_generator import PDFGenerator

# --- Helper Functions (L-7sab) ---
def get_dashboard_stats_data(start_date, end_date):
    total_avances = Transaction.objects.filter(date__range=[start_date, end_date]).aggregate(total=Sum('avance'))['total'] or 0
    total_paiements = Paiement.objects.filter(date__range=[start_date, end_date]).aggregate(total=Sum('amount'))['total'] or 0
    total_entrances = Entrance.objects.filter(date__range=[start_date, end_date]).aggregate(total=Sum('amount'))['total'] or 0
    total_dakhil = total_avances + total_paiements + total_entrances
    total_masarif_clients = Transaction.objects.filter(date__range=[start_date, end_date]).aggregate(total=Sum('total_frais'))['total'] or 0
    total_masarif_3amma = Expense.objects.filter(date__range=[start_date, end_date]).aggregate(total=Sum('amount'))['total'] or 0
    total_masarif = total_masarif_clients + total_masarif_3amma
    return total_dakhil, total_masarif
def get_dashboard_chart_data(num_months=12):
    today = datetime.now(); data_dakhil = []; data_masarif = []; labels = []
    for i in range(num_months - 1, -1, -1): 
        target_date = today - timedelta(days=i*30); start_date = target_date.replace(day=1).strftime("%Y-%m-%d")
        next_month = (target_date.replace(day=1) + timedelta(days=32)).replace(day=1)
        end_date = (next_month - timedelta(days=1)).strftime("%Y-%m-%d")
        month_label = target_date.strftime("%b-%Y")
        if month_label not in labels:
            labels.append(month_label)
            dakhil, masarif = get_dashboard_stats_data(start_date, end_date)
            data_dakhil.append(dakhil); data_masarif.append(masarif)
    return labels, data_dakhil, data_masarif
def get_profit_net_data(start_date, end_date):
    profit = Transaction.objects.filter(date__range=[start_date, end_date]).aggregate(total=Sum('profit'))['total'] or 0
    return profit
def get_expenses_by_category_data(start_date, end_date):
    return Expense.objects.filter(date__range=[start_date, end_date]).values('category').annotate(total=Sum('amount')).order_by('-total')
def get_entrances_by_source_data(start_date, end_date):
    return Entrance.objects.filter(date__range=[start_date, end_date]).values('source').annotate(total=Sum('amount')).order_by('-total')
def get_entrances_in_period_data(start_date, end_date):
    return Entrance.objects.filter(date__range=[start_date, end_date]).order_by('-date')
def generate_pie_chart(data, title, value_field='total', label_field='category'):
    fig = Figure(facecolor='#2B3E50'); ax = fig.add_subplot(111)
    theme_fg = '#FFFFFF'; theme_bg = '#2B3E50'; ax.set_title(title, color=theme_fg)
    if not data:
        ax.text(0.5, 0.5, "Pas de données", horizontalalignment='center', verticalalignment='center', fontsize=12, color=theme_fg)
        fig.gca().set_facecolor(theme_bg)
    else:
        labels = [row[label_field] for row in data]; sizes = [row[value_field] for row in data]; total = sum(sizes)
        def make_autopct(values):
            def my_autopct(pct):
                val = (pct*total/100.0); return f'{pct:.1f}%\n({val:,.0f} DH)'
            return my_autopct
        colors = cm.Reds_r(np.linspace(0.4, 0.8, len(sizes))) if 'Dépenses' in title else cm.Greens_r(np.linspace(0.4, 0.8, len(sizes)))
        ax.pie(sizes, autopct=make_autopct(sizes), startangle=90, colors=colors, 
               pctdistance=0.85, textprops={'color':"black", 'fontsize': 9, 'weight':'bold'})
        centre_circle = mpatches.Circle((0,0), 0.70, fc=theme_bg)
        fig.gca().add_artist(centre_circle)
        legend = ax.legend(labels, title="Catégories", loc="center left", bbox_to_anchor=(0.9, 0, 0.5, 1))
        legend.get_title().set_color(theme_fg)
        for text in legend.get_texts(): text.set_color(theme_fg)
        ax.axis('equal')
    fig.tight_layout()
    buf = io.BytesIO(); fig.savefig(buf, format='png', facecolor=fig.get_facecolor())
    buf.seek(0); chart_image = base64.b64encode(buf.read()).decode('utf-8'); buf.close()
    return chart_image

# -----------------------------------------------
# === L-VIEWS (L-Pages) ===
# -----------------------------------------------

def dashboard_view(request):
    # ... (Bqa kifma howa) ...
    today_str = datetime.now().strftime("%Y-%m-%d"); dakhil_today, masarif_today = get_dashboard_stats_data(today_str, today_str)
    today = datetime.now(); start_of_month = today.replace(day=1).strftime("%Y-%m-%d")
    dakhil_month, masarif_month = get_dashboard_stats_data(start_of_month, today_str)
    stats = {"dakhil_today": dakhil_today, "masarif_today": masarif_today, "dakhil_month": dakhil_month, "masarif_month": masarif_month}
    labels, data_dakhil, data_masarif = get_dashboard_chart_data(num_months=12)
    fig = Figure(facecolor='#2B3E50'); ax = fig.add_subplot(111)
    ax.set_facecolor('#3E5164'); ax.tick_params(colors='white')
    ax.yaxis.label.set_color('white'); ax.xaxis.label.set_color('white'); ax.title.set_color('white')
    x = np.arange(len(labels)); width = 0.35 
    rects1 = ax.bar(x - width/2, data_dakhil, width, label='Dakhil', color='#198754') 
    rects2 = ax.bar(x + width/2, data_masarif, width, label='Masarif', color='#DC3545') 
    ax.set_ylabel('Montant (DH)'); ax.set_title('Dakhil vs. Masarif (12 Mois)')
    ax.set_xticks(x, labels, rotation=45, ha='right'); legend = ax.legend()
    for text in legend.get_texts(): text.set_color('white')
    ax.grid(axis='y', linestyle='--', alpha=0.3); fig.tight_layout()
    buf = io.BytesIO(); fig.savefig(buf, format='png', facecolor=fig.get_facecolor())
    buf.seek(0); chart_image = base64.b64encode(buf.read()).decode('utf-8'); buf.close()
    context = {'stats': stats, 'chart_image': chart_image}
    return render(request, 'gestion/dashboard.html', context)

def client_list_view(request):
    # ... (Bqa kifma howa) ...
    clients = Client.objects.all().order_by('-created_at')
    context = {'clients': clients}
    return render(request, 'gestion/client_list.html', context)

def transaction_list_view(request):
    # ... (Bqa kifma howa) ...
    transactions = Transaction.objects.select_related('client').all().order_by('-date', '-id')[:500]
    context = {'transactions': transactions}
    return render(request, 'gestion/transaction_list.html', context)

def expense_list_view(request):
    # ... (Bqa kifma howa) ...
    expenses = Expense.objects.all().order_by('-date', '-id')[:500]
    context = {'expenses': expenses}
    return render(request, 'gestion/expense_list.html', context)

def entrance_list_view(request):
    # ... (Bqa kifma howa) ...
    entrances = Entrance.objects.all().order_by('-date', '-id')[:500]
    context = {'entrances': entrances}
    return render(request, 'gestion/entrance_list.html', context)

def history_clients_list_view(request):
    # ... (Bqa kifma howa) ...
    clients = Client.objects.all().order_by('name')
    context = {'clients': clients}
    return render(request, 'gestion/history_clients_list.html', context)

def client_history_detail_view(request, client_id):
    # ... (Bqa kifma howa) ...
    client = get_object_or_404(Client, id=client_id)
    transactions = Transaction.objects.filter(client=client).order_by('-date')
    paiements = Paiement.objects.filter(client=client).order_by('-date')
    total_commandes = transactions.aggregate(models.Sum('amount'))['amount__sum'] or 0
    total_avances = transactions.aggregate(models.Sum('avance'))['avance__sum'] or 0
    total_paiements_libres = paiements.aggregate(models.Sum('amount'))['amount__sum'] or 0
    total_paye = total_avances + total_paiements_libres
    solde_final = total_commandes - total_paye
    all_payments = []
    for tx in transactions:
        if tx.avance > 0:
            all_payments.append({'date': tx.date, 'notes': f"Avance sur Cmd #{tx.id}", 'amount': tx.avance})
    for p in paiements:
        all_payments.append({'date': p.date, 'notes': p.notes, 'amount': p.amount})
    all_payments.sort(key=lambda x: x['date'], reverse=True)
    context = {
        'client': client, 'transactions': transactions, 'all_payments': all_payments,
        'summary': {'total_commandes': total_commandes, 'total_paye': total_paye, 'solde_final': solde_final}
    }
    return render(request, 'gestion/client_history_detail.html', context)

def analysis_view(request):
    # ... (Bqa kifma howa) ...
    today = datetime.now(); default_start = today.replace(day=1).strftime("%Y-%m-%d"); default_end = today.strftime("%Y-%m-%d")
    start_date = request.GET.get('start', default_start); end_date = request.GET.get('end', default_end)
    total_dakhil, total_masarif = get_dashboard_stats_data(start_date, end_date)
    profit_net = get_profit_net_data(start_date, end_date); bilan_final = total_dakhil - total_masarif
    summary = {'total_dakhil': total_dakhil, 'total_masarif': total_masarif, 'profit_net': profit_net, 'bilan_final': bilan_final}
    expenses_by_cat = get_expenses_by_category_data(start_date, end_date)
    entrances_by_source = get_entrances_by_source_data(start_date, end_date)
    entrances_list = get_entrances_in_period_data(start_date, end_date)
    chart_expenses = generate_pie_chart(expenses_by_cat, "Dépenses par Catégorie", 'total', 'category')
    chart_entrances = generate_pie_chart(entrances_by_source, "Entrées par Source", 'total', 'source')
    context = {
        'start_date': start_date, 'end_date': end_date, 'summary': summary,
        'expenses_by_cat': expenses_by_cat, 'entrances_list': entrances_list,
        'chart_expenses': chart_expenses, 'chart_entrances': chart_entrances
    }
    return render(request, 'gestion/analysis.html', context)

def delivery_list_view(request):
    # ... (Bqa kifma howa) ...
    deliveries = Delivery.objects.select_related('client').all().order_by('date')
    context = {'deliveries': deliveries}
    return render(request, 'gestion/delivery_list.html', context)

def settings_view(request):
    # ... (Bqa kifma howa) ...
    settings, created = AppSettings.objects.get_or_create(pk=1)
    if request.method == 'POST':
        settings.company_name = request.POST.get('company_name')
        settings.company_address = request.POST.get('company_address')
        settings.company_tel = request.POST.get('company_tel')
        settings.company_if = request.POST.get('company_if')
        settings.company_ice = request.POST.get('company_ice')
        settings.save()
        messages.success(request, 'Paramètres enregistrés avec succès!')
        return redirect('settings')
    context = {'settings': settings}
    return render(request, 'gestion/settings.html', context)

# -----------------------------------------------
# 🟢 ISLA7 (v4.0): L-Function dial l-PDF
# -----------------------------------------------
def generate_pdf_statement(request, client_id):
    # 1. N-jibo l-data
    client = get_object_or_404(Client, id=client_id)
    transactions_qs = Transaction.objects.filter(client=client).order_by('date')
    paiements_qs = Paiement.objects.filter(client=client).order_by('date')
    settings, created = AppSettings.objects.get_or_create(pk=1) 

    # 2. N-7sbo l-Résumé
    total_commandes = transactions_qs.aggregate(models.Sum('amount'))['amount__sum'] or 0
    total_avances = transactions_qs.aggregate(models.Sum('avance'))['avance__sum'] or 0
    total_paiements_libres = paiements_qs.aggregate(models.Sum('amount'))['amount__sum'] or 0
    total_paye = total_avances + total_paiements_libres
    solde_final = total_commandes - total_paye
    summary_data = {
        "total_cmd": total_commandes,
        "total_paye": total_paye,
        "solde": solde_final
    }
    
    # 3. N-Wjdo l-data l-l-PDF
    
    # L-liste dial l-Transactions (4 items)
    transactions_data = []
    for t in transactions_qs:
        transactions_data.append(
            (t.date, t.category or "", t.details or "", f"{t.amount:,.2f}")
        )

    # L-liste dial l-Paiements (3 items)
    all_payments_data = []
    for tx in transactions_qs.filter(avance__gt=0): 
        all_payments_data.append(
            (tx.date, f"Avance sur Cmd #{tx.id}", f"{tx.avance:,.2f}")
        )
    for p in paiements_qs:
        all_payments_data.append(
            (p.date, p.notes or "Paiement", f"{p.amount:,.2f}")
        )
    all_payments_data.sort(key=lambda x: x[0]) 

    # 4. N-creyiw l-response dial l-PDF
    response = HttpResponse(content_type='application/pdf')
    file_name = f"Releve_{client.name}_{datetime.now().strftime('%Y-%m-%d')}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{file_name}"'

    try:
        pdf = PDFGenerator(response, settings)
        
        # 5. N-passiw l-data l-s7i7a
        pdf.generate_statement(
            client_name=client.name, 
            transactions_data=transactions_data, 
            paiements_data=all_payments_data,   
            summary_data=summary_data
        )
        return response
    except Exception as e:
        print(f"Erreur PDF: {e}")
        messages.error(request, f"Mochkil f l-génération PDF: {e}")
        return redirect('client-history-detail', client_id=client_id)