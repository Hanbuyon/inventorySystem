from django import forms

from .models import Category, Product, Sale, SalesItem


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'description', 'price', 'stock_quantity']


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['customer_name', 'notes']


class SalesItemForm(forms.ModelForm):
    class Meta:
        model = SalesItem
        fields = ['sale', 'product', 'quantity']

    def save(self, commit=True):
        sales_item = super().save(commit=False)
        if not sales_item.pk or (self.has_changed() and 'product' in self.changed_data):
            sales_item.unit_price = sales_item.product.price
        if commit:
            sales_item.save()
        return sales_item
