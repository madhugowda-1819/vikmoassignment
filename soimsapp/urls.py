from django.urls import path
from . import views
from rest_framework import routers

router = routers.DefaultRouter()
router.register('api/products', views.ProductViewSet)
router.register('api/inventory', views.InventoryViewSet)
router.register('api/orders', views.OrderViewSet)
router.register('api/orders/<int:pk>/confirm', views.OrderViewSet, basename='confirm')
router.register('api/orders/<int:pk>/deliver', views.OrderViewSet, basename='deliver')
router.register('api/dealers', views.DealerViewSet)
router.register('api/orderitems', views.OrderItemViewSet)


urlpatterns = router.urls
