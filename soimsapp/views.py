from .models import *
from rest_framework import viewsets
from .serializers import *
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action
from django.db import transaction

# Create your views here.

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


    def update(self, request, *args, **kwargs):

        order = self.get_object()

        if order.status != 'draft':
            return Response(
                {'error': 'Only draft orders can be edited.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().update(request, *args, **kwargs)


    def destroy(self, request, *args, **kwargs):

        order = self.get_object()
    
        # Delivered orders cannot be deleted
        if order.status == "delivered":
            return Response(
                {"error": "Delivered orders cannot be deleted"},
                status=status.HTTP_400_BAD_REQUEST
            )
    
        with transaction.atomic():
        
            # Restore stock if order was confirmed
            if order.status == "confirmed":
            
                for item in order.items.all():
                
                    inventory = Inventory.objects.select_for_update().get(
                        product=item.product
                    )
    
                    inventory.quantity += item.quantity
                    inventory.save()
    
            order.delete()
    
        return Response(
            {"message": "Order deleted and stock restored"},
            status=status.HTTP_200_OK
        )


    @action(detail=True, methods=['GET', 'POST'])
    def confirm(self, request, pk=None):

        order = self.get_object()

        if order.status != 'draft':
            return Response(
                {'error': 'Only draft orders can be confirmed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        stock_issues = []

        for item in order.items.all():

            inventory = Inventory.objects.filter(product=item.product).first()

            if not inventory:
                return Response(
                    {'error': f'Inventory missing for {item.product.name}'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if item.quantity > inventory.quantity:

                stock_issues.append({
                    'product': item.product.name,
                    'available': inventory.quantity,
                    'required': item.quantity
                })


        if stock_issues:
            return Response(
                {'error': 'Insufficient stock', 'details': stock_issues},
                status=status.HTTP_400_BAD_REQUEST
            )


        with transaction.atomic():

            for item in order.items.all():

                inventory = Inventory.objects.select_for_update().get(
                    product=item.product
                )

                inventory.quantity -= item.quantity
                inventory.save()


        order.status = 'confirmed'
        order.save()

        return Response({'message': 'Order confirmed successfully'})


    @action(detail=True, methods=['GET', 'POST'])
    def deliver(self, request, pk=None):

        order = self.get_object()

        if order.status != 'confirmed':
            return Response(
                {'error': 'Only confirmed orders can be delivered.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'delivered'
        order.save()

        return Response({'message': 'Order delivered successfully'})
    
class DealerViewSet(viewsets.ModelViewSet):
    queryset = Dealer.objects.all()
    serializer_class = DealerSerializer

class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer

