# from django.urls import path
# from core.views import home,menu,reserve_table,my_orders,view_cart,checkout,add_to_cart,register,user_login,user_logout

# urlpatterns = [
#     path('',home, name='home'),
#     path('menu/',menu, name='menu'),
#     path('add-to-cart/<int:item_id>/',add_to_cart, name='add_to_cart'),
#     path('cart/',view_cart, name='view_cart'),
#     path('checkout/',checkout, name='checkout'),
#     path('reserve/',reserve_table, name='reserve_table'),
#     path('orders/',my_orders, name='my_orders'),
#     path('register/',register, name='register'),
#     path('login/',user_login, name='login'),
#     path('logout/',user_logout, name='logout'),
# ]




from django.urls import path
from core.views import home,menu_view,add_to_cart,view_cart,checkout,place_order,order_success,my_orders,reservation_view,my_orders,reservation_success,dashboard,staff_dashboard,staff_update_order




urlpatterns = [
    path('',home, name='home'),
    path('menu/',menu_view, name='menu'),
    path('add-to-cart/<int:item_id>/',add_to_cart, name='add_to_cart'),
    path('cart/',view_cart, name='view_cart'),
    path('checkout/',checkout, name='checkout'),
    path('place-order/', place_order, name='place_order'),
    path('order-success/',order_success, name='order_success'),
    path('orders/', my_orders, name='my_orders'),

    path('reserve/',reservation_view, name='reservation'),
    path('reserve-success/',reservation_success, name='reservation_success'),

    # Dashboards
    path('dashboard/',dashboard, name='dashboard'),
    path('staff/dashboard/',staff_dashboard, name='staff_dashboard'),
    path('staff/update-order/',staff_update_order, name='staff_update_order'),
]
