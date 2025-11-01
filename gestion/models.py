# Fichier: gestion/models.py (v3.1 - Zedt l-Settings)
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator

# --- Model 1: Client ---
class Client(models.Model):
    # ... (Kifma howa) ...
    name = models.CharField(max_length=200)
    tel = models.CharField(max_length=50, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    def __str__(self): return self.name

# --- Model 2: Transaction ---
class Transaction(models.Model):
    # ... (Kifma howa) ...
    client = models.ForeignKey(Client, on_delete=models.CASCADE) 
    date = models.DateField(default=timezone.now)
    category = models.CharField(max_length=100, blank=True, null=True)
    details = models.TextField(blank=True, null=True)
    amount = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
    avance = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
    prix_bois = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
    prix_chant = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
    frais_livraison = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
    accessoires = models.FloatField(default=0.0, validators=[MinValueValidator(0.0)])
    total_frais = models.FloatField(default=0.0, editable=False)
    profit = models.FloatField(default=0.0, editable=False)
    reste_a_payer = models.FloatField(default=0.0, editable=False)
    def __str__(self): return f"Transaction dial {self.client.name} f {self.date}"
    def save(self, *args, **kwargs):
        self.total_frais = self.prix_bois + self.prix_chant + self.frais_livraison + self.accessoires
        self.profit = self.amount - self.total_frais
        self.reste_a_payer = self.amount - self.avance
        super().save(*args, **kwargs)

# --- Model 3: Dépenses (Expenses) ---
class Expense(models.Model):
    # ... (Kifma howa) ...
    CATEGORY_CHOICES = [("Stock Bois", "Stock Bois"), ("Stock Chant", "Stock Chant"), ("Transport", "Transport"), ("Facturat", "Facturat (Eau, Électricité...)"), ("Khedma", "Khedma (Main d'oeuvre)"), ("Accessoires", "Accessoires (Vis, etc.)"), ("Autre", "Autre")]
    date = models.DateField(default=timezone.now)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, default='Autre')
    description = models.CharField(max_length=255)
    amount = models.FloatField(validators=[MinValueValidator(0.01)])
    def __str__(self): return f"{self.date} - {self.category} - {self.amount} DH"

# --- Model 4: Entrées (Entrances) ---
class Entrance(models.Model):
    # ... (Kifma howa) ...
    SOURCE_CHOICES = [("Vente Bois", "Vente Bois (Particulier)"), ("Vente Chant", "Vente Chant (Particulier)"), ("Vente Accessoires", "Vente Accessoires"), ("Prestation Service", "Prestation Service (Découpe, etc.)"), ("Autre", "Autre")]
    date = models.DateField(default=timezone.now)
    source = models.CharField(max_length=100, choices=SOURCE_CHOICES, default='Autre')
    amount = models.FloatField(validators=[MinValueValidator(0.01)])
    def __str__(self): return f"{self.date} - {self.source} - {self.amount} DH"

# --- Model 5: Paiements (hors-avances) ---
class Paiement(models.Model):
    # ... (Kifma howa) ...
    client = models.ForeignKey(Client, on_delete=models.CASCADE) 
    date = models.DateField(default=timezone.now)
    amount = models.FloatField(validators=[MinValueValidator(0.01)])
    notes = models.CharField(max_length=255, blank=True, null=True)
    def __str__(self): return f"Paiement {self.amount} DH mn {self.client.name}"

# --- Model 6: Calendrier (Deliveries) ---
class Delivery(models.Model):
    # ... (Kifma howa) ...
    client = models.ForeignKey(Client, on_delete=models.CASCADE) 
    date = models.DateField(default=timezone.now)
    duration_days = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    description = models.CharField(max_length=255)
    def __str__(self): return f"Livraison l {self.client.name} f {self.date}"

# -----------------------------------------------
# 🟢 JDIID (v3.1): Model 7 - Paramètres (Settings)
# -----------------------------------------------
class AppSettings(models.Model):
    # Hada model "Singleton", ghadi n-creyiw fih ghir item wa7ed (ID=1)
    company_name = models.CharField(max_length=200, default="Smiya dialek Hna")
    company_address = models.TextField(blank=True, null=True)
    company_tel = models.CharField(max_length=50, blank=True, null=True)
    company_if = models.CharField(max_length=100, blank=True, null=True) # Identifiant Fiscale
    company_ice = models.CharField(max_length=100, blank=True, null=True) # ICE
    
    # Ghadi nziddo l-theme mn be3d
    # app_theme = models.CharField(max_length=50, default="superhero")

    def __str__(self):
        return "Paramètres l-Application"

    # N-forsiw bach ykoun dima ghir wa7ed
    def save(self, *args, **kwargs):
        self.pk = 1
        super(AppSettings, self).save(*args, **kwargs)

    class Meta:
        verbose_name_plural = "Paramètres l-Application"