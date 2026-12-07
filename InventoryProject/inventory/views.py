from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User, auth
from .forms import CategoryForm, ProductForm, SaleForm, SalesItemForm
from .models import Category, Product, Sale, SalesItem


def index(request):
    return redirect('category_list')


def dashboard(request):
    cats = Category.objects.all()
    prods = Product.objects.all()
    sales = Sale.objects.all()
    low_stock = Product.objects.filter(stock_quantity__lt=5)
    return render(request, 'inventory/dashboard.html',{'categories': cats, 'products': prods, 'sales': sales, 'lowstock': low_stock})
    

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
    return render(request, 'inventory/product_list.html', {'products': Product.objects.select_related('category').order_by('name')})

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


def sale_list(request):
    sales = Sale.objects.order_by('-sale_date')
    return render(request, 'inventory/sale_list.html', {'sales': sales})


def sale_detail(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    return render(request, 'inventory/sale_detail.html', {'sale': sale, 'sales_items': sale.sales_items.select_related('product').order_by('pk'), 'total': sum(item.subtotall for item in sale.sales_items.all()),})


def invoice(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    return render(request, 'inventory/invoice.html', {'sale': sale, 'sales_items': sale.sales_items.select_related('product').order_by('pk'), 'total': sum(item.subtotall for item in sale.sales_items.all()),})

def sale_create(request):
    form = SaleForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        sale = form.save()
        return redirect('sale_detail', pk=sale.pk)
    return render(request, 'inventory/sale_form.html', {'form': form})


def sale_update(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    form = SaleForm(request.POST if request.method == 'POST' else None, instance=sale)
    if request.method == 'POST' and form.is_valid():
        sale = form.save()
        return redirect('sale_detail', pk=sale.pk)
    return render(request, 'inventory/sale_form.html', {'form': form, 'sale': sale})


def sale_delete(request, pk):
    sale = get_object_or_404(Sale, pk=pk)
    if request.method == 'POST':
        sale.delete()
        return redirect('sale_list')
    return render(request, 'inventory/sale_confirm_delete.html', {'sale': sale})


def sales_item_create(request, sale_pk):
    sale = get_object_or_404(Sale, pk=sale_pk)
    form = SalesItemForm(request.POST if request.method == 'POST' else None, initial={'sale': sale})
    if request.method == 'POST' and form.is_valid():
        try:
            sales_item = form.save()
        except ValidationError as error:
            form.add_error(None, error)
        else:
            return redirect('sale_detail', pk=sales_item.sale_id)
    return render(request, 'inventory/sales_item_form.html', {'form': form, 'sale': sale})


def sales_item_update(request, pk):
    sales_item = get_object_or_404(SalesItem, pk=pk)
    form = SalesItemForm(request.POST if request.method == 'POST' else None, instance=sales_item)
    if request.method == 'POST' and form.is_valid():
        try:
            sales_item = form.save()
        except ValidationError as error:
            form.add_error(None, error)
        else:
            return redirect('sale_detail', pk=sales_item.sale_id)
    return render(request, 'inventory/sales_item_form.html', {'form': form,'sale': sales_item.sale,'sales_item': sales_item,})


def sales_item_delete(request, pk):
    sales_item = get_object_or_404(SalesItem, pk=pk)
    sale_pk = sales_item.sale_id
    if request.method == 'POST':
        sales_item.delete()
        if sale_pk:
            return redirect('sale_detail', pk=sale_pk)
        return redirect('sale_list')
    return render(request, 'inventory/sales_item_confirm_delete.html', {'sales_item': sales_item})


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