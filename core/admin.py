from django.contrib import admin
from core.models import Customer, Category, MenuItem, Table, Reservation, Order, OrderItem, Payment

admin.site.register(Customer)
admin.site.register(Category)
admin.site.register(MenuItem)
admin.site.register(Table)
admin.site.register(Reservation)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Payment)
