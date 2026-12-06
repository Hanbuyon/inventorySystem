import uuid
from django.core.exceptions import ValidationError
from django.db import models, transaction

# Create your models here.

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=120)
    sku = models.CharField(max_length=50, unique=True, editable=False)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    
    def save(self, *args, **kwargs):
        if not self.sku:
            self.sku = uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Sale(models.Model):
    customer_name = models.CharField(max_length=100)
    sale_date = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Sale #{self.pk} - {self.customer_name}"


class SalesItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name="sold_product")
    sale = models.ForeignKey(Sale, on_delete=models.SET_NULL, null=True, blank=True, related_name="sales_items")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotall = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def clean(self):
        if not self.product:
            raise ValidationError("You must choose a product.")
        if self.quantity <= 0:
            raise ValidationError("The wanted quantity should be more than 0.")

        quantity_to_deduct = self.quantity
        if self.pk:
            old_item = SalesItem.objects.filter(pk=self.pk).first()
            if old_item and old_item.product_id == self.product_id:
                quantity_to_deduct = self.quantity - old_item.quantity

        if quantity_to_deduct > self.product.stock_quantity:
            raise ValidationError("The wanted quantity is more than the available quantity in stock.")

    def save(self, *args, **kwargs):
        if self.product and (self.unit_price is None or not self.pk):
            self.unit_price = self.product.price
        if self.unit_price is not None:
            self.subtotall = self.unit_price * self.quantity
        self.full_clean()

        with transaction.atomic():
            old_item = None
            if self.pk:
                old_item = SalesItem.objects.select_for_update().filter(pk=self.pk).first()

            old_product = None
            if old_item and old_item.product_id and old_item.product_id != self.product_id:
                old_product = Product.objects.select_for_update().get(pk=old_item.product_id)
                old_product.stock_quantity += old_item.quantity
                old_product.save(update_fields=['stock_quantity'])

            product = Product.objects.select_for_update().get(pk=self.product_id)
            self.product = product
            self.clean()

            quantity_to_deduct = self.quantity
            if old_item and old_item.product_id == self.product_id:
                quantity_to_deduct -= old_item.quantity
            product.stock_quantity -= quantity_to_deduct
            product.save(update_fields=['stock_quantity'])
            self.subtotall = self.unit_price * self.quantity
            super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        with transaction.atomic():
            item = SalesItem.objects.select_for_update().get(pk=self.pk)
            if item.product_id:
                product = Product.objects.select_for_update().get(pk=item.product_id)
                product.stock_quantity += item.quantity
                product.save(update_fields=['stock_quantity'])
            return super().delete(*args, **kwargs)

    def __str__(self):
        product_name = self.product.name if self.product else "Deleted Product."
        return product_name