from django.shortcuts import render, redirect, get_object_or_404
from app.models import PostModel, CategoryModel, ProfileModel,OrderModel,PaymentModel
from django.contrib.auth.models import User
from django.db.models import Q
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# Create your views here.
def index(request):
    search = request.GET.get("search")
    categories = CategoryModel.objects.all()
    posts = PostModel.objects.all().order_by("-created_at")
    profiles = ProfileModel.objects.all()
    if search:
        posts = posts.filter(
            Q(title__contains=search)
            | Q(price__contains=search)
            | Q(description__contains=search)
            | Q(category__name__contains=search)
        )
    else:
        posts = posts   
    return render(
        request,
        "index.html",
        {"posts": posts, "categories": categories, "search": search,'profiles':profiles,'numbers':range(8)},
    )

def post_create(request):
    if request.method == "POST":
        category = request.POST.get("category")
        post = PostModel.objects.create(
            title=request.POST.get("title"),
            price=request.POST.get("price"),
            description=request.POST.get("description"),
            image=request.FILES.get("image"),
            category_id=category,
            owner = request.user
        )
        post.save()
        messages.success(request, "post create successfully")
        return redirect("/")


def post_update(request, pk, category_id):
    if request.method == "POST":
        category = CategoryModel.objects.get(id=category_id)
        post = PostModel.objects.get(id=pk)
        title = request.POST.get("title")
        price = request.POST.get("price")
        description = request.POST.get("description")
        image = request.FILES.get("image")
        category = request.POST.get("category")

        post.category_id = category
        post.title = title
        post.price = price
        post.description = description
        if image:
            if post.image:
                post.image.delete()
            post.image = image
        post.save()
        return redirect("/")


def post_delete(request, pk):
    if request.method == "POST":
        post = PostModel.objects.get(id=pk)
        if post.image:
            post.image.delete()
        post.delete()
        return redirect("/")

def category_post(request, category_id):
    category = CategoryModel.objects.get(id=category_id)
    posts = PostModel.objects.filter(category_id=category.id).order_by("-created_at")
    return render(request, "category_post.html", {"category": category, "posts": posts})


def category_create(request):
    if request.method == "POST":
        category = CategoryModel.objects.create(
            name=request.POST.get("category_name"),
            image=request.FILES.get("category_image"),
        )
        category.save()
    return redirect("/")


def category_update(request, pk):
    if request.method == "POST":
        category = CategoryModel.objects.get(id=pk)
        name = request.POST.get("name")
        image = request.POST.get("image")
        category.name = name
        if image:
            if category.image:
                category.image.delete()
            category.image = image
        category.save()
        messages.error(request, "category update successfully")
        return redirect("/")

def category_delete(request, pk):
    if request.method == "POST":
        category = CategoryModel.objects.get(id=pk)
        if category.image:
            category.image.delete()
        category.delete()
        return redirect("/")

def login_view(request):
    if request.method == "GET":
        return render(request, "login.html")
    if request.method == "POST":
        user = authenticate(
            username=request.POST.get("username"), password=request.POST.get("password")
        )
        if user:
            login(request, user)
            messages.success(request, "login successfully")
            return redirect("/")
        else:
            return redirect("/login/")


def logout_view(request):
    logout(request)
    messages.warning(request, "logout successfully")
    return redirect("/login/")


def register(request):
    if request.method == "POST":
        image = request.FILES.get("image")
        user = User.objects.create_user(
            username=request.POST.get("username"),
            email=request.POST.get("email"),
            password=request.POST.get("password"),
        )

        user.save()
        return redirect("/login/")

def profile(request,pk):
    orders= OrderModel.objects.filter(Q(owner_id=pk)|Q(customer_id=pk)).order_by('-created_at')
    payments = PaymentModel.objects.filter(user_id = pk)
    profiles = ProfileModel.objects.filter(owner_id = pk)
    return render(request,'profile.html',{'profiles':profiles,'payments':payments,"orders":orders})

def profile_create(request):
    if request.method == "POST":
        profile = ProfileModel.objects.create(
            image = request.FILES.get('image'),
            owner = request.user
        )
        profile.save()
        messages.success(request,'profile create successfully')
        return redirect(f'/profile/{request.user.id}/')
    
def profile_update(request,pk):
    if request.method == "POST":
        profile = ProfileModel.objects.get(id=pk)
        image = request.FILES.get('image')

        if image:
            if profile.image:
                profile.image.delete()
            profile.image = image
        profile.save()
        return redirect(f'/profile/{request.user.id}/')
    
def profile_delete(request,pk):
    if request.method == "POST":
        profile = ProfileModel.objects.get(id=pk)
        if profile.image:
            profile.image.delete()
        profile.delete()
    return redirect(f"/profile/{request.user.id}/")
# =========================payment=========================================

def payment_create(request):
    if request.method == "POST":
        payment = PaymentModel.objects.create(
            name = request.POST.get('name'),
            number = request.POST.get('number'),
            image = request.FILES.get('image'),
            user = request.user
        )
        payment.save()
        messages.success(request,'Payment create successful')
        return redirect(f'/profile/{request.user.id}/')
def payment_update(request,pk):
    if request.method == "POST":
        payment = PaymentModel.objects.get(id=pk)
        name = request.POST.get('name')
        number = request.POST.get('number')
        image = request.FILES.get('image')
        payment.name = name
        payment.number = number
        if image:
            if payment.image:
                payment.image.delete()
            payment.image = image
        payment.save()
        return redirect(f'/profile/{request.user.id}/')
    
def payment_delete(request,pk):
    payment = PaymentModel.objects.get(id=pk)
    if request.method == "GET":
        return render(request,'profile.html')
    if request.method == "POST":
        
        if payment.image:
            payment.image.delete()
        payment.delete()
        return redirect(f'/profile/{request.user.id}/')
# ===============Order=========================
@login_required(login_url='/login/')
def order_amount(request,pk):
    post = PostModel.objects.get(id=pk)
    payments = PaymentModel.objects.all()
    if request.method == "POST":
        price = int(post.price)
        qty = int(request.POST.get('quantity'))
        total = price * qty

        return render(request,'order.html',{'price':price,"qty":qty,'total':total,'payments':payments,'post':post})

def order_create(request,pk):
    post = PostModel.objects.get(id=pk)
    payments = PaymentModel.objects.all()
    if request.method == "GET":
        return render(request,'order.html',{'payments':payments,'post':post})
    if request.method == "POST":
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        total_price = int(request.POST.get('total_price'))
        customer_name = request.POST.get('customer_name')
        customer_phone = request.POST.get('customer_phone')
        customer_email = request.POST.get('customer_email')
        customer_address = request.POST.get('customer_address')
        order_note = request.POST.get('order_note')
        payment_id = request.POST.get('payment')
        screenshot = request.FILES.get('screenshot')
        order = OrderModel.objects.create(
            price = price,
            quantity = quantity,
            total_price = total_price,
            customer_name = customer_name,
            customer_phone = customer_phone,
            customer_email = customer_email,
            customer_address = customer_address,
            order_note = order_note,
            payment_id = payment_id,
            screenshot = screenshot,
            image = post.image,
            order_item= post.title,
            owner = post.owner,
            customer = request.user,
        )
        order.save()
        messages.success(request,'order create successfully')
        return redirect('/')

def reorder(request,pk):
    payments = PaymentModel.objects.all()
    order = OrderModel.objects.get(id=pk)
    if request.method == "GET":
        return render(request,"reorder.html",{"order":order,"payments":payments})
    if request.method == "POST":
        order.order_item = request.POST.get('order_item')
        order.total_price = int(request.POST.get('total_price'))
        order.customer_name = request.POST.get('customer_price')
        order.customer_email = request.POST.get('customer_email')
        order.customer_phone = request.POST.get('customer_phone')
        order.customer_address = request.POST.get('customer_address')
        order.quantity = request.POST.get('quantity')
        order.order_note = request.POST.get('order_note')
        order.status = OrderModel.PENDING
        if order.screenshot:
            order.screenshot.delete()
        order.screenshot = request.FILES.get('screenshot')
        order.save()
        return redirect(f"/profile/{request.user.id}/")
        

def order_confirmed(request,pk):
    order = OrderModel.objects.get(id=pk)
    if request.method == "POST":
        return render(request,"profile.html")
    if request.method == "GET":
        order.status = OrderModel.CONFIRMED
        order.cancel_description = ''
        order.save()
        return redirect(f"/profile/{request.user.id}/")
    
def order_cancelled(request,pk):
    order = OrderModel.objects.get(id=pk)
    if request.method == "GET":
        return render(request,'profile.html')
    if request.method == "POST":
        order.status = OrderModel.CANCELLED
        order.cancel_description = request.POST.get('cancel_description')
        order.save()
        return redirect(f"/profile/{request.user.id}/")
        

def order_delete(request,pk):
    order = OrderModel.objects.get(id=pk)
    if request.method == "POST":
        if order.screenshot:
            order.screenshot.delete()
        order.delete()
        messages.success(request,'order delete successfully')
        return redirect(f'/profile/{request.user.id}/')

def page_not_found(request):
    return render(request,'page_not_found.html')