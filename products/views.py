from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category
from django.db.models import Q

from django.contrib.auth.decorators import login_required


def home(request):
    query = request.GET.get('q')  # search keyword

    category_id = request.GET.get('category')
    min_price = request.GET.get('min')
    max_price = request.GET.get('max')

    products = Product.objects.all()
    
     # Search
    if query:
        products = Product.objects.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

     # Category filter
    if category_id:
        products = products.filter(category_id=category_id)

    # Price filter
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    
    categories = Category.objects.all()
        
    context = {
        'products': products,
        'categories': categories,
        
    }
    return render(request, 'products/home.html',context)


def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    context = {'product': product}
    return render(request, 'products/product_detail.html', context)



# CART
# @login_required(login_url='login')
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)

    cart = request.session.get('cart', {})

    if str(id) in cart:
        cart[str(id)]['quantity'] += 1
    else:
        cart[str(id)] = {
            'name': product.name,
            'price': product.price,
            'quantity': 1,
            'image': product.image.url if product.image else ''
        }

    request.session['cart'] = cart
    return redirect('cart')




# @login_required(login_url='login')
def remove_from_cart(request, id):
    cart = request.session.get('cart', {})

    if str(id) in cart:
        del cart[str(id)]
        request.session['cart'] = cart

    return redirect('cart')



#Cart increase decrease


def increase_qty(request, id):
    cart = request.session.get('cart', {})
    id = str(id)

    if id in cart:
        cart[id]['quantity'] += 1

    request.session['cart'] = cart
    return redirect('cart')



def decrease_qty(request, id):
    cart = request.session.get('cart', {})
    id = str(id)

    if id in cart:
        cart[id]['quantity'] -= 1

        if cart[id]['quantity'] <= 0:
            del cart[id]

    request.session['cart'] = cart
    return redirect('cart')




def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0

    for key, item in cart.items():
        item_total = item['price'] * item['quantity']
        total += item_total

        cart_items.append({
        'id': key,
        'name': item['name'],
        'price': item['price'],
        'quantity': item['quantity'],
        'item_total': item_total,
        'image': item['image'] if 'image' in item else ''
})


    return render(request, 'products/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

#  """Clear the entire cart"""

def clear_cart(request):
    if 'cart' in request.session:
        del request.session['cart']
    return redirect('cart')



@login_required(login_url='login')
def checkout(request):
    cart = request.session.get('cart',[])
    total = sum(item['price'] * item['quantity'] for item in cart.values())


    if request.method == 'POST':
        request.session['cart']= {}
        return render(request, 'products/checkout_success.html',{'total':total})
    return render(request, 'products/checkout.html',{'cart':cart, 'total':total})





@login_required(login_url='login')
def checkout_view(request):
    cart = request.session.get('cart', {})
    total = sum(item['price'] * item['quantity'] for item in cart.values())

    if request.method == 'POST':
        # Here you can save order to DB if you want
        request.session['cart'] = {}  # clear cart
        return render(request, 'products/checkout_success.html', {'total': total})

    return render(request, 'products/checkout.html', {
        'cart_items': cart,
        'total': total
    })