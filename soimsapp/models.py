from django.db import models
from django.db.models import Sum
import uuid
from django.utils import timezone
# Create your models here.

class Product(models.Model):
    sku = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['sku']),
        ]

    def __str__(self):
        return self.name
    
class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    quantity = models.PositiveIntegerField(default=0)
    updated_by = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product.name} Stock: {self.quantity}"
    
class Dealer(models.Model):
    dealer_code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, unique=True)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
class Order(models.Model):
    status_choices = [ ('draft', 'Draft'), 
                      ('confirmed', 'Confirmed'), 
                      ('delivered', 'Delivered'), ]
    
    order_number = models.CharField(max_length=100, unique=True, editable=False)
    dealer = models.ForeignKey(Dealer, on_delete=models.PROTECT, related_name='orders')
    status = models.CharField(max_length=20, choices=status_choices, default='draft')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['order_number']),
            models.Index(fields=['status']),
        ]

    def update_total_amount(self):
        total = self.items.aggregate(total=Sum('line_total'))['total'] or 0.00
        self.total_amount = total
        self.save(update_fields=['total_amount'])

    def save(self, *args, **kwargs):
        if not self.order_number:
            date = timezone.now().strftime("%Y%m%d")
            unique_id = uuid.uuid4().hex[:4].upper()
            self.order_number = f"ORD-{date}-{unique_id}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_number} - {self.dealer.name}"
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        unique_together = ('order', 'product')

    def save(self, *args, **kwargs):
        if self.order.status != "draft":
            raise ValueError("Cannot modify items for confirmed or delivered orders")
    
        self.line_total = self.unit_price * self.quantity
        super().save(*args, **kwargs)
        self.order.update_total_amount()

    def __str__(self):
        return f"{self.product.name} x {self.quantity} for Order {self.order.order_number}"
