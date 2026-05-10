from django.shortcuts import render, redirect, get_object_or_404
from app.models import (
    PostModel,
    CategoryModel,
    ProfileModel,
    OrderModel,
    PaymentModel,
    AdminRequestModel,
    SuggestModel
)
from django.contrib.auth.models import User
from django.db.models import Q
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
import random
from django.contrib.auth.models import Group
# Create your views here.
def index(request):
    posts = PostModel.objects.all().order_by("-created_at")[:10]
    profiles = ProfileModel.objects.all()
    return render(request,'index.html',{"posts":posts,'profiles':profiles})
def search_view(request):
    posts = PostModel.objects.all()
    categories = CategoryModel.objects.all()
    search = request.GET.get('search')
    if search:
        posts = posts.filter(
            Q(title__icontains = search)|
            Q(price__icontains = search)|
            Q(description__icontains = search)|
            Q(category__name__icontains = search)
        )
        return render(request,'shop.html',{"search":search,'posts':posts,'categories':categories})
def shop(request):
    categories = CategoryModel.objects.all()
    posts = PostModel.objects.all().order_by("-created_at")
    profiles = ProfileModel.objects.all()
    return render(
        request,
        "shop.html",
        {
            "posts": posts,
            "categories": categories,
            "profiles": profiles,
            "numbers": range(12),
        },
    )

def about_us(request):
    letters = SuggestModel.objects.all().order_by("-created_at")
    return render(request,'about_us.html',{"letters":letters})

def post_create(request):
    has_payment = PaymentModel.objects.filter(user=request.user).exists()
    if not has_payment:
        messages.error(request, "Please Create your payment first ! ")
        return redirect(f"/profile/{request.user.id}/")
    if request.method == "POST":

        category = request.POST.get("category")
        post = PostModel.objects.create(
            title=request.POST.get("title"),
            price=request.POST.get("price"),
            description=request.POST.get("description"),
            image=request.FILES.get("image"),
            category_id=category,
            owner=request.user,
        )
        post.save()
        messages.success(request, "post create successfully")
        return redirect("/shop")


def post_update(request, pk, category_id):
    category = CategoryModel.objects.get(id=category_id)
    post = PostModel.objects.get(id=pk)
    if request.method == "GET":
        return render(request, "profile.html", {"post": post, "category": category})
    if request.method == "POST":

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
        return redirect("/shop")


def post_delete(request, pk):
    if request.method == "POST":
        post = PostModel.objects.get(id=pk)
        if post.image:
            post.image.delete()
        post.delete()
        return redirect("/shop")


# =======================category==============================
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
    return redirect("/shop")


def category_update(request, pk):
    if request.method == "POST":
        category = CategoryModel.objects.get(id=pk)
        name = request.POST.get("name")
        image = request.FILES.get("image")
        category.name = name
        if image:
            if category.image:
                category.image.delete()
            category.image = image
        category.save()
        messages.success(request, "category update successfully")
        return redirect("/shop")


def category_delete(request, pk):
    if request.method == "POST":
        category = CategoryModel.objects.get(id=pk)
        if category.image:
            category.image.delete()
        category.delete()
        return redirect("/shop")


# ===============================login================================
def login_view(request):
    if request.method == "GET":
        return render(request, "login.html", {"step": 1})
    if request.method == "POST":
        user = authenticate(
            username=request.POST.get("username"), password=request.POST.get("password")
        )
        if user:
            login(request, user)
            messages.success(request, "login successfully")
            if ProfileModel.objects.filter(owner=request.user).exists():
                return redirect("/")
            else:
                return render(request, "login.html", {"step": 3})
        else:
            messages.error(request, "username or password is wrong ! ")
            return render(request, "login.html", {"step": 1})


def logout_view(request):
    logout(request)
    messages.warning(request, "logout successfully")
    return redirect("/login/")


def register(request):
    if request.method == "POST":
        step = request.POST.get("step")
        if step == "1":
            username = request.POST.get("username")
            email = request.POST.get("email")
            password = request.POST.get("password")
            confirm_password = request.POST.get("confirm_password")
            otp = str(random.randint(100000, 999999))
            request.session["username"] = username
            request.session["email"] = email
            request.session["password"] = password
            request.session["otp"] = otp
            if password == confirm_password:
                send_mail(
                    "Your OTP Code",
                    f"your otp code is {otp}",
                    "htetnyinyi61@gmail.com",
                    [email],
                    fail_silently=False,
                )
                return render(request, "login.html", {"otp": otp, "step": 2})
            else:
                messages.error(request, "password do not match")
                return render(
                    request, "login.html", {"error": "password do not match", "step": 1}
                )
        elif step == "2":
            user_otp = request.POST.get("otp")
            real_otp = request.session.get("otp")
            if user_otp == real_otp:
                User.objects.create_user(
                    username=request.session.get("username"),
                    email=request.session.get("email"),
                    password=request.session.get("password"),
                )
                messages.success(request, "register successful , Please Login")
                return redirect("/login/")
            else:
                messages.error(request, "Invalid OTP")
                return render(
                    request, "login.html", {"error": "Invalid OTP", "step": 2}
                )
    return render(request, "login.html", {"step": 1})


def forgot_password(request):
    if request.method == "GET":
        return render(request, "login.html", {"step": 4})
    if request.method == "POST":
        email = request.POST.get("email")
        if not User.objects.filter(email=email).exists():
            messages.error(request, "email not found")
            return render(request, "login.html")
        otp = str(random.randint(100000, 999999))
        request.session["otp"] = otp
        request.session["email"] = email
        send_mail(
            "Your OTP Code",
            f"your otp code is {otp}",
            "htetnyinyi61@gmail.com",
            [email],
            fail_silently=False,
        )
        return render(request, "login.html", {"step": 4})


def verify_otp(request):
    if request.method == "GET":
        return render(request, "login.html", {"step": 4})
    if request.method == "POST":
        step = request.POST.get("step")
        if step == "4":
            user_otp = request.POST.get("user_otp")
            otp = request.session.get("otp")
            
            if user_otp == otp:
                messages.success(request, "OTP Confirmed")
                return render(request, "login.html", {"step": 5})
            else:
                messages.error(request, "Wrong OTP")
                return render(request, "login.html", {"step": 4})


def reset_password(request):

    if request.method == "POST":
        step = request.POST.get("step")
        if step == "5":
            password = request.POST.get("password")
            confirm_password = request.POST.get("confirm_password")
            email = request.session.get("email")
            if password != confirm_password:
                messages.error(request, "password does not match")
                return render(request, "login.html", {"step": 5})
            user = User.objects.get(email=email)
            user.set_password(password)
            user.save()
            return render(request, "login.html", {"step": 1})


# =================================Profile=====================================
@login_required(login_url="/login/")
def profile(request, pk):
    categories = CategoryModel.objects.all()
    posts = PostModel.objects.filter(owner_id=pk)
    orders = OrderModel.objects.filter(Q(owner_id=pk) | Q(customer_id=pk)).order_by(
        "-created_at"
    )
    payments = PaymentModel.objects.filter(user_id=pk)
    profiles = ProfileModel.objects.filter(owner_id=pk)
    page_admin = False
    is_admin = False
    if request.user.is_authenticated:
        page_admin = request.user.groups.filter(name="page_admin").exists()
        is_admin = request.user.groups.filter(name="admin").exists()
        req = (
            AdminRequestModel.objects.filter(user_id=pk).order_by("created_at").first()
        )
    return render(
        request,
        "profile.html",
        {
            "profiles": profiles,
            "payments": payments,
            "orders": orders,
            "posts": posts,
            "categories": categories,
            "page_admin": page_admin,
            "is_admin": is_admin,
            "req": req,
        },
    )


def profile_create(request):

    if request.method == "POST":

        profile = ProfileModel.objects.create(
            image=request.FILES.get("image"), owner=request.user
        )
        profile.save()
        messages.success(request, "profile create successfully")
        return redirect("/shop/")


def profile_update(request, pk):
    if request.method == "POST":
        profile = ProfileModel.objects.get(id=pk)
        image = request.FILES.get("image")

        if image:
            if profile.image:
                profile.image.delete()
            profile.image = image
        profile.save()
        return redirect(f"/profile/{request.user.id}/")


def profile_delete(request, pk):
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
            name=request.POST.get("name"),
            number=request.POST.get("number"),
            image=request.FILES.get("image"),
            user=request.user,
        )
        payment.save()
        messages.success(request, "Payment create successful")
        return redirect(f"/profile/{request.user.id}/")


def payment_update(request, pk):
    if request.method == "POST":
        payment = PaymentModel.objects.get(id=pk)
        name = request.POST.get("name")
        number = request.POST.get("number")
        image = request.FILES.get("image")
        payment.name = name
        payment.number = number
        if image:
            if payment.image:
                payment.image.delete()
            payment.image = image
        payment.save()
        return redirect(f"/profile/{request.user.id}/")


def payment_delete(request, pk):
    payment = PaymentModel.objects.get(id=pk)
    if request.method == "GET":
        return render(request, "profile.html")
    if request.method == "POST":

        if payment.image:
            payment.image.delete()
        payment.delete()
        return redirect(f"/profile/{request.user.id}/")


# ===============Order=========================
@login_required(login_url="/login/")
def order_amount(request, pk):
    post = PostModel.objects.get(id=pk)
    payments = PaymentModel.objects.all()
    if request.method == "POST":
        price = int(post.price)
        qty = int(request.POST.get("quantity"))
        total = price * qty

        return render(
            request,
            "order.html",
            {
                "price": price,
                "qty": qty,
                "total": total,
                "payments": payments,
                "post": post,
            },
        )


def order_create(request, pk):
    post = PostModel.objects.get(id=pk)
    payments = PaymentModel.objects.all()
    if request.method == "GET":
        return render(request, "order.html", {"payments": payments, "post": post})
    if request.method == "POST":
        price = request.POST.get("price")
        quantity = request.POST.get("quantity")
        total_price = int(request.POST.get("total_price"))
        customer_name = request.POST.get("customer_name")
        customer_phone = request.POST.get("customer_phone")
        customer_email = request.POST.get("customer_email")
        customer_address = request.POST.get("customer_address")
        order_note = request.POST.get("order_note")
        payment_id = request.POST.get("payment")
        screenshot = request.FILES.get("screenshot")
        order = OrderModel.objects.create(
            price=price,
            quantity=quantity,
            total_price=total_price,
            customer_name=customer_name,
            customer_phone=customer_phone,
            customer_email=customer_email,
            customer_address=customer_address,
            order_note=order_note,
            payment_id=payment_id,
            screenshot=screenshot,
            image=post.image,
            order_item=post.title,
            owner=post.owner,
            customer=request.user,
        )
        order.save()
        messages.success(request, "order create successfully")
        return redirect("/shop/")


def reorder(request, pk):
    payments = PaymentModel.objects.all()
    order = OrderModel.objects.get(id=pk)
    if request.method == "GET":
        return render(request, "reorder.html", {"order": order, "payments": payments})
    if request.method == "POST":
        order.order_item = request.POST.get("order_item")
        order.total_price = int(request.POST.get("total_price"))
        order.customer_name = request.POST.get("customer_price")
        order.customer_email = request.POST.get("customer_email")
        order.customer_phone = request.POST.get("customer_phone")
        order.customer_address = request.POST.get("customer_address")
        order.quantity = request.POST.get("quantity")
        order.order_note = request.POST.get("order_note")
        order.status = OrderModel.PENDING
        if order.screenshot:
            order.screenshot.delete()
        order.screenshot = request.FILES.get("screenshot")
        order.save()
        return redirect(f"/profile/{request.user.id}/")


def order_confirmed(request, pk):
    order = OrderModel.objects.get(id=pk)
    if request.method == "POST":
        return render(request, "profile.html")
    if request.method == "GET":
        order.status = OrderModel.CONFIRMED
        order.save()
        return redirect(f"/profile/{request.user.id}/")


def order_cancelled(request, pk):
    order = OrderModel.objects.get(id=pk)
    if request.method == "GET":
        return render(request, "profile.html")
    if request.method == "POST":
        order.status = OrderModel.CANCELLED
        order.cancel_description = request.POST.get("cancel_description")
        order.save()
        return redirect(f"/profile/{request.user.id}/")


def order_delete(request, pk):
    order = OrderModel.objects.get(id=pk)
    if request.method == "POST":
        if order.screenshot:
            order.screenshot.delete()
        order.delete()
        messages.success(request, "order delete successfully")
        return redirect(f"/profile/{request.user.id}/")


@login_required(login_url="/login/")
def request_admin(request):
    if request.method == "POST":
        name = request.POST.get("name")
        image = request.FILES.get("image")
        AdminRequestModel.objects.get_or_create(user=request.user, name=name, image=image)
        return redirect(f"/profile/{request.user.id}/")

@login_required(login_url="/login/")
def request_pending(request):
    if request.user.groups.filter(name="admin").exists() or request.user.is_superuser:
        request_pending = AdminRequestModel.objects.filter(status="pending")
    else:
        messages.error(request, "Something went wrong .")
        return redirect(f"/profile/{request.user.id}/")

    return render(request, "profile.html", {"request_pending": request_pending})

@login_required(login_url="/login/")
def request_approved(request, pk):
    req = get_object_or_404(AdminRequestModel, id=pk)
    user = req.user
    page_admin = Group.objects.get(name="page_admin")
    if not user.groups.filter(name="page_admin").exists():
        user.groups.add(page_admin)
    req.status = "approved"
    req.save()
    return redirect(f"/profile/{request.user.id}/")

@login_required(login_url="/login/")
def request_cancelled(request, pk):
    req = get_object_or_404(AdminRequestModel, id=pk)
    req.status = "cancelled"
    req.save()
    return redirect(f"/profile/{request.user.id}/")

def request_resend(request, pk):
    if request.method == "POST":
        name = request.POST.get("name")
        image = request.POST.get("image")
        req = get_object_or_404(AdminRequestModel, id=pk)
        req.status = "pending"
        req.name = name
        if image:
            if req.image:
                req.image.delete()
            req.image = image
        req.save()
        return redirect(f"/profile/{request.user.id}/")

def suggest_us(request):
    if request.method == "GET":
        return render(request,"about_us.html")
    if request.method == "POST":
        letter = SuggestModel.objects.create(
            author = request.user,
            letter = request.POST.get("letter")
        )
        messages.success(request,"Message send successfully")
        return redirect("/about/us")

def page_not_found(request):
    return render(request, "page_not_found.html")
