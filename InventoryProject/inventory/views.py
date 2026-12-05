from django.contrib import messages
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User, auth
from .forms import CategoryForm, ProductForm
from .models import Category, Product


def index(request):
    return redirect('category_list')


def category_list(request):
    cats = Category.objects.order_by('name')
    return render(request, 'inventory/category_list.html',{'categories': cats,})


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    prods= category.products.order_by('name')
    return render(request, 'inventory/category_detail.html', {'category': category,'products':prods })




def category_create(request):
    form = CategoryForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        category = form.save()
        return redirect('category_detail', pk=category.pk)
    return render(request, 'inventory/category_form.html', {'form': form})


def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST if request.method == 'POST' else None,instance=category,)
    
    if request.method == 'POST' and form.is_valid():
        category = form.save()
        return redirect('category_detail', pk=category.pk)
    return render(request, 'inventory/category_form.html', {'form': form,'category': category,})


def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        try:
            category.delete()
        except ProtectedError:
            messages.error(request, 'This category cannot be deleted while it has products.')
            return redirect('category_detail', pk=category.pk)
        return redirect('category_list')
    
    return render(request, 'inventory/category_confirm_delete.html', {'category': category,})





def product_list(request):
    return render(request, 'inventory/product_list.html', {'products': Product.objects.select_related('category').order_by('name'),})

def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related('category'), pk=pk)
    return render(request, 'inventory/product_detail.html', {'product': product})



def product_create(request):
    form = ProductForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        product = form.save()
        return redirect('product_detail', pk=product.pk)
    return render(request, 'inventory/product_form.html', {'form': form})


def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST if request.method == 'POST' else None,instance=product,)
    if request.method == 'POST' and form.is_valid():
        product = form.save()
        return redirect('product_detail', pk=product.pk)
    
    return render(request, 'inventory/product_form.html', {'form': form,'product': product,})


def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('product_list')
    return render(request, 'inventory/product_confirm_delete.html', {'product': product,})



def login(request):
    
    if request.method == 'POST':
        username = request.POST['username']
        password= request.POST['password']
        
        user = auth.authenticate(username=username, password= password)
        
        if user is not None:
            auth.login(request, user)
            return redirect('category_list')
        else:
            messages.info(request, 'invalid data')
            return redirect('login')
    else:
        return render(request, 'inventory/login.html')
    
    
def logout(request):
    auth.logout(request)
    return redirect('/')