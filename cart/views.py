from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Cart, CartItem
from books.models import Book


@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    context = {
        'cart': cart,
        'items': cart.items.all(),
    }
    return render(request, 'cart/cart.html', context)


@login_required
def add_to_cart(request, pk):
    if request.method == 'POST':
        book = get_object_or_404(Book, pk=pk)
        quantity = int(request.POST.get('quantity', 1))
        
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            book=book,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        messages.success(request, f'{book.name} added to cart!')
        
        if request.htmx:
            return JsonResponse({'success': True, 'message': 'Added to cart'})
        
        return redirect(request.META.get('HTTP_REFERER', 'home'))


@login_required
def update_cart_item(request, pk):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Cart updated!')
        
        if request.htmx:
            return render(request, 'cart/cart_item.html', {'item': cart_item})
        
        return redirect('cart')


@login_required
def remove_from_cart(request, pk):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
        cart_item.delete()
        messages.success(request, 'Item removed from cart!')
        
        if request.htmx:
            return JsonResponse({'success': True})
        
        return redirect('cart')
