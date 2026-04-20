from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Comment


def home(request):
    products = Product.objects.all()
    return render(request, 'shop/home.html', {'products': products})
    


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    comments = product.comments.all()


    if request.method == 'POST':
        if request.user.is_authenticated:
            text = request.POST.get('text', '').strip()
            if text:
                Comment.objects.create(
                    product=product,
                    author=request.user,
                    text=text
                )
            return redirect('shop:product_detail', pk=product.pk)
        
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'comments': comments,
    })