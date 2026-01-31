from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone



class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,default=1)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True,default="")

    def __str__(self):
        return self.user.username

class Category(models.Model):
    name = models.CharField(max_length=100)
    def __str__(self):
        return self.name

class MenuItem(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Table(models.Model):
    table_number = models.IntegerField(unique=True,default=1)
    seats = models.IntegerField(default=4)
    def __str__(self):
        return f"Table {self.table_number}"

class Reservation(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE,default=1)
    table = models.ForeignKey(Table, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    created_at = models.DateTimeField(default=timezone.now)
    def __str__(self):
        return f"Reservation {self.id} by {self.customer}"

class Order(models.Model):
    STATUS_CHOICES = [
        ('CREATED','Created'),
        ('PREPARING','Preparing'),
        ('READY','Ready'),
        ('SERVED','Served'),
    ]
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='CREATED')
    ordered_at = models.DateTimeField(default=timezone.now)
    def __str__(self):
        return f"Order {self.id} - {self.customer.user.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=8, decimal_places=2,default=0)
    def __str__(self):
        return f"{self.item.name} x {self.quantity}"

class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=[('PENDING','Pending'),('PAID','Paid')], default='PENDING')
    paid_at = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return f"Payment for Order {self.order.id} - {self.status}"
