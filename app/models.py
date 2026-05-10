from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class CategoryModel(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(null=True,upload_to="categories/")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categorys"

class PostModel(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    owner = models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    price = models.IntegerField(default=0)
    image = models.ImageField(null=True,upload_to='posts/')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    category = models.ForeignKey(CategoryModel,on_delete=models.CASCADE,null=True)
    class Meta:
        verbose_name = "Post"
        verbose_name_plural = "Posts"

class ProfileModel(models.Model):
    image = models.ImageField(upload_to='profiles')
    owner = models.OneToOneField(User,on_delete=models.CASCADE,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Profile'
        verbose_name_plural = "Profiles"

class PaymentModel(models.Model):
    name = models.CharField(max_length=255)
    number = models.CharField(max_length=255)
    image = models.ImageField(upload_to="payment", blank=True,null=True)
    user = models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = 'Payments'

class OrderModel(models.Model):
    PENDING = 'pending'
    CONFIRMED = 'confirmed'
    CANCELLED = 'cancelled'
    STATUS_CHOICES = (
        (PENDING,'Pending'),
        (CONFIRMED,'Confirmed'),
        (CANCELLED,'Cancelled')
    )
    status = models.CharField(max_length=50,choices=STATUS_CHOICES,default=PENDING)
    cancel_description = models.TextField(null=True,blank=True)
    customer = models.ForeignKey(User,on_delete=models.CASCADE,null=True,)
    owner = models.ForeignKey(User,on_delete=models.CASCADE,null=True,related_name="orders")
    post = models.ForeignKey(PostModel,on_delete=models.CASCADE,null=True,related_name="orders")
    price = models.IntegerField(null=True,default=0)
    order_item = models.CharField(max_length=255,null=True)
    image = models.ImageField(upload_to='orders')
    total_price = models.BigIntegerField(null=True,default=0)
    customer_name = models.CharField(max_length=255,null=True)
    customer_phone = models.CharField(max_length=50,null=True)
    quantity = models.IntegerField(null=True,default=0)
    customer_email = models.EmailField(null=True)
    customer_address = models.TextField(null=True)
    order_note = models.TextField(blank=True,null=True)
    payment = models.ForeignKey(PaymentModel,on_delete=models.CASCADE,blank=True,null=True)
    screenshot = models.ImageField(upload_to='screenshot',null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name = "Order"
        verbose_name_plural = 'Orders'

class OrderStatus(models.Model):
    
    admin_cancel = models.TextField(null=True)
    customer_cancel = models.TextField(null=True)

class AdminRequestModel(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    name = models.CharField(max_length=50,null=True)
    image = models.ImageField(upload_to="admin_request",null=True)
    status = models.CharField(max_length=10,choices=(
        ('pending','Pending'),
        ('approved','Approved'),
        ('rejected','Rejected')
    ),default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.user.username
    
class SuggestModel(models.Model):
    author = models.ForeignKey(User,on_delete=models.CASCADE,null=True)
    letter = models.TextField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "letter",
        verbose_name_plural = "letters"