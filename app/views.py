from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Userdata, Ad, Product, Category, RecentView
from .forms import RegistrationForm, LoginForm, ProductForm
from django.contrib.auth.hashers import make_password, check_password
import json

def login_page(request):
    return render(request, 'booknook_login.html')

def register_page(request):
    return render(request, 'booknook_sign.html')

@csrf_exempt
def signup_user(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            form = RegistrationForm(data)
            if form.is_valid():
                user = form.save(commit=False)
                user.Password = make_password(form.cleaned_data['Password'])
                user.save()
                return JsonResponse({'message': 'Registration successful'}, status=200)
            else:
                errors = {field: error[0] for field, error in form.errors.items()}
                return JsonResponse({'error': errors}, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid request method'}, status=405)

@csrf_exempt
def login_user(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            form = LoginForm(data)
            if form.is_valid():
                email = form.cleaned_data['Email']
                password = form.cleaned_data['Password']
                try:
                    user = Userdata.objects.get(Email=email)
                    if check_password(password, user.Password):
                        request.session['user_id'] = user.id
                        request.session['user_name'] = user.Name
                        return JsonResponse({'message': 'Login successful', 'redirect': '/landing/'}, status=200)
                    else:
                        return JsonResponse({'error': 'Invalid password'}, status=400)
                except Userdata.DoesNotExist:
                    return JsonResponse({'error': 'Email not registered'}, status=400)
            else:
                errors = {field: error[0] for field, error in form.errors.items()}
                return JsonResponse({'error': errors}, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid request method'}, status=405)

def landing(request):
    selected_category = request.GET.get('category')
    categories = Category.objects.all()
    products = Product.objects.all()
    if selected_category and selected_category != "#":
        products = Product.objects.filter(category__name=selected_category)[:24]
    else:
        products = Product.objects.all()[:24]
    ads = Ad.objects.all()[:2]
    if 'user_id' in request.session:
        recents = RecentView.objects.filter(user_id=request.session['user_id']).select_related('product')[:12]
    else:
        recent_product_ids = request.session.get('recent_products', [])
        recents = Product.objects.filter(id__in=recent_product_ids)[:12]
    
    return render(request, 'booknook_landing.html', {
        'products': products,
        'categories': categories,
        'ads': ads,
        'recent_products': recents,
    })

def single_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if 'user_id' in request.session:
        user = get_object_or_404(Userdata, id=request.session['user_id'])
        RecentView.objects.get_or_create(user=user, product=product)
    else:
        recent_products = request.session.get('recent_products', [])
        if product_id not in recent_products:
            recent_products.insert(0, product_id)
            request.session['recent_products'] = recent_products[:12]
            request.session.modified = True
    return render(request, 'single_product.html', {'product': product})

@csrf_exempt
def track_recent_view(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        if 'user_id' in request.session:
            user = get_object_or_404(Userdata, id=request.session['user_id'])
            RecentView.objects.get_or_create(user=user, product=product)
        else:
            recent_products = request.session.get('recent_products', [])
            if product_id not in recent_products:
                recent_products.insert(0, product_id)
                request.session['recent_products'] = recent_products[:12]
                request.session.modified = True
        return JsonResponse({'message': 'View tracked successfully'})
    return JsonResponse({'message': 'Invalid request'}, status=400)

def get_recent_views(request):
    if 'user_id' in request.session:
        recents = RecentView.objects.filter(user_id=request.session['user_id']).select_related('product')[:12]
        recent_products = [{
            'id': view.product.id,
            'name': view.product.name,
            'image': view.product.image.url,
            'secondary_image': view.product.secondary_image.url if view.product.secondary_image else view.product.image.url,
            'description': view.product.sortdescription or view.product.description,
            'price': str(view.product.price),
        } for view in recents]
    else:
        recent_product_ids = request.session.get('recent_products', [])
        recent_products = Product.objects.filter(id__in=recent_product_ids)[:12]
        recent_products = [{
            'id': product.id,
            'name': product.name,
            'image': product.image.url,
            'secondary_image': product.secondary_image.url if product.secondary_image else product.image.url,
            'description': product.sortdescription or product.description,
            'price': str(product.price),
        } for product in recent_products]
    return JsonResponse(recent_products, safe=False)

@csrf_exempt
def add_to_cart_api(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = int(data.get('quantity', 1))
        try:
            product = Product.objects.get(id=product_id)
            cart = request.session.get('cart', {})
            cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
            request.session['cart'] = cart
            request.session.modified = True
            return JsonResponse({
                'message': f'{product.name} added to cart',
                'product': {
                    'id': product.id,
                    'name': product.name,
                    'price': str(product.price),
                    'image': product.image.url,
                },
                'quantity': quantity
            })
        except Product.DoesNotExist:
            return JsonResponse({'message': 'Product not found'}, status=404)
    return JsonResponse({'message': 'Invalid request'}, status=400)

@csrf_exempt
def update_cart_quantity(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = int(data.get('quantity'))
        cart = request.session.get('cart', {})
        if quantity < 1:
            cart.pop(str(product_id), None)
        else:
            cart[str(product_id)] = quantity
        request.session['cart'] = cart
        request.session.modified = True
        return JsonResponse({'message': 'Quantity updated'})
    return JsonResponse({'message': 'Invalid request'}, status=400)

@csrf_exempt
def remove_from_cart(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        product_id = data.get('product_id')
        cart = request.session.get('cart', {})
        cart.pop(str(product_id), None)
        request.session['cart'] = cart
        request.session.modified = True
        return JsonResponse({'message': 'Item removed'})
    return JsonResponse({'message': 'Invalid request'}, status=400)

def search_products(request):
    query = request.GET.get('query', '')
    category = request.GET.get('category', '')
    products = Product.objects.all()
    if query:
        products = products.filter(name__icontains=query)
    if category and category != '#':
        products = products.filter(category__name=category)
    products = products[:24]
    response = [{
        'id': product.id,
        'name': product.name,
        'image': product.image.url,
        'secondary_image': product.secondary_image.url if product.secondary_image else product.image.url,
        'description': product.sortdescription or product.description,
        'price': str(product.price),
    } for product in products]
    return JsonResponse(response, safe=False)

def product(request):
    return render(request, 'products.html')

def add_to_cart(request):
    return render(request, 'addtocart.html')

def about(request):
    return render(request, 'about.html')

def profile(request):
    if 'user_id' not in request.session:
        return redirect('booknook_login')
    return render(request, 'profile.html')

def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('landing')
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form})