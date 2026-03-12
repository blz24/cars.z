from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from .models import Car, CarReview, FavoriteCar
from .forms import CarForm, CarReviewForm, CarSearchForm
from accounts.models import UserProfile


def car_list(request):
    cars = Car.objects.filter(is_sold=False)
    form = CarSearchForm(request.GET or None)
    
    if form.is_valid():
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            cars = cars.filter(Q(brand__icontains=search) | Q(model__icontains=search) | Q(name__icontains=search))
        
        if form.cleaned_data.get('brand'):
            cars = cars.filter(brand__icontains=form.cleaned_data['brand'])
        
        if form.cleaned_data.get('min_price'):
            cars = cars.filter(price__gte=form.cleaned_data['min_price'])
        
        if form.cleaned_data.get('max_price'):
            cars = cars.filter(price__lte=form.cleaned_data['max_price'])
        
        if form.cleaned_data.get('year'):
            cars = cars.filter(year=form.cleaned_data['year'])
        
        if form.cleaned_data.get('condition'):
            cars = cars.filter(condition=form.cleaned_data['condition'])
    
    paginator = Paginator(cars, 12)
    page_number = request.GET.get('page')
    cars = paginator.get_page(page_number)
    
    context = {
        'cars': cars,
        'form': form,
    }
    return render(request, 'cars/car_list.html', context)


def car_detail(request, pk):
    car = get_object_or_404(Car, pk=pk)
    reviews = car.reviews.all()
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    
    if request.method == 'POST' and request.user.is_authenticated:
        form = CarReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.car = car
            review.reviewer = request.user
            try:
                review.save()
                messages.success(request, 'Your review has been posted!')
                return redirect('cars:car_detail', pk=car.pk)
            except Exception as e:
                messages.error(request, 'You have already reviewed this car.')
    else:
        form = CarReviewForm()
    
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = FavoriteCar.objects.filter(user=request.user, car=car).exists()
    
    context = {
        'car': car,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'form': form,
        'is_favorite': is_favorite,
    }
    return render(request, 'cars/car_detail.html', context)


@login_required(login_url='accounts:login')
def add_car(request):
    profile = UserProfile.objects.get(user=request.user)
    if profile.user_type not in ['seller', 'spare_parts_vendor']:
        messages.error(request, 'Only sellers and spare parts vendors can add cars.')
        return redirect('home')
    
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)
        if form.is_valid():
            car = form.save(commit=False)
            car.seller = request.user
            car.save()
            messages.success(request, 'Car added successfully!')
            return redirect('cars:car_detail', pk=car.pk)
    else:
        form = CarForm()
    
    context = {'form': form}
    return render(request, 'cars/add_car.html', context)


@login_required(login_url='accounts:login')
def edit_car(request, pk):
    car = get_object_or_404(Car, pk=pk)
    
    if car.seller != request.user:
        messages.error(request, 'You can only edit your own cars.')
        return redirect('cars:car_detail', pk=car.pk)
    
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            form.save()
            messages.success(request, 'Car updated successfully!')
            return redirect('cars:car_detail', pk=car.pk)
    else:
        form = CarForm(instance=car)
    
    context = {'form': form, 'car': car}
    return render(request, 'cars/edit_car.html', context)


@login_required(login_url='accounts:login')
def delete_car(request, pk):
    car = get_object_or_404(Car, pk=pk)
    
    if car.seller != request.user:
        messages.error(request, 'You can only delete your own cars.')
        return redirect('cars:car_detail', pk=car.pk)
    
    if request.method == 'POST':
        car.delete()
        messages.success(request, 'Car deleted successfully!')
        return redirect('cars:car_list')
    
    return render(request, 'cars/delete_car.html', {'car': car})


@login_required(login_url='accounts:login')
def toggle_favorite(request, pk):
    car = get_object_or_404(Car, pk=pk)
    favorite, created = FavoriteCar.objects.get_or_create(user=request.user, car=car)
    
    if not created:
        favorite.delete()
        messages.success(request, 'Car removed from favorites.')
    else:
        messages.success(request, 'Car added to favorites!')
    
    return redirect('cars:car_detail', pk=car.pk)


@login_required(login_url='accounts:login')
def my_favorites(request):
    favorites = FavoriteCar.objects.filter(user=request.user).select_related('car')
    paginator = Paginator(favorites, 12)
    page_number = request.GET.get('page')
    favorites = paginator.get_page(page_number)
    
    context = {'favorites': favorites}
    return render(request, 'cars/my_favorites.html', context)


@login_required(login_url='accounts:login')
def my_cars(request):
    cars = Car.objects.filter(seller=request.user)
    paginator = Paginator(cars, 12)
    page_number = request.GET.get('page')
    cars = paginator.get_page(page_number)
    
    context = {'cars': cars}
    return render(request, 'cars/my_cars.html', context)
