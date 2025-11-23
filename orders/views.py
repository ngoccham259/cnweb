from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order, OrderItem
from cart.models import Cart


@login_required
def checkout(request):
    try:
        cart = request.user.cart
        items = cart.items.all()
        
        if not items:
            messages.error(request, 'Your cart is empty!')
            return redirect('cart')
        
        context = {
            'cart': cart,
            'items': items,
        }
        return render(request, 'orders/checkout.html', context)
    except Cart.DoesNotExist:
        messages.error(request, 'Your cart is empty!')
        return redirect('cart')


@login_required
def process_payment(request):
    if request.method == 'POST':
        try:
            cart = request.user.cart
            items = cart.items.all()
            
            if not items:
                messages.error(request, 'Your cart is empty!')
                return redirect('cart')
            
            selected_items = request.POST.getlist('selected_items')
            if not selected_items:
                messages.error(request, 'Please select at least one item to purchase!')
                return redirect('checkout')
            
            total = sum(item.subtotal() for item in items if str(item.id) in selected_items)
            
            order = Order.objects.create(
                user=request.user,
                total_price=total,
                status='paid'
            )
            
            for item in items:
                if str(item.id) in selected_items:
                    OrderItem.objects.create(
                        order=order,
                        book=item.book,
                        quantity=item.quantity,
                        price=item.book.price
                    )
                    item.delete()
            
            messages.success(request, 'Payment successful! Your order has been placed.')
            return redirect('home')
            
        except Cart.DoesNotExist:
            messages.error(request, 'Your cart is empty!')
            return redirect('cart')


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/order_history.html', {'orders': orders})
