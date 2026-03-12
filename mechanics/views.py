from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from .models import Mechanic, MechanicReview
from .forms import MechanicForm, MechanicReviewForm, MechanicFilterForm
from accounts.models import UserProfile


def mechanic_list(request):
    mechanics = Mechanic.objects.all()
    form = MechanicFilterForm(request.GET or None)
    
    if form.is_valid():
        if form.cleaned_data.get('location'):
            location = form.cleaned_data['location']
            mechanics = mechanics.filter(location__icontains=location)
        
        if form.cleaned_data.get('min_rating'):
            min_rating = form.cleaned_data['min_rating']
            mechanics = mechanics.filter(rating__gte=min_rating)
    
    paginator = Paginator(mechanics, 12)
    page_number = request.GET.get('page')
    mechanics = paginator.get_page(page_number)
    
    context = {
        'mechanics': mechanics,
        'form': form,
    }
    return render(request, 'mechanics/mechanic_list.html', context)


def mechanic_detail(request, pk):
    mechanic = get_object_or_404(Mechanic, pk=pk)
    reviews = mechanic.reviews.all()
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    
    if request.method == 'POST' and request.user.is_authenticated:
        form = MechanicReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.mechanic = mechanic
            review.reviewer = request.user
            try:
                review.save()
                # Update mechanic rating
                mechanic.rating = mechanic.reviews.aggregate(Avg('rating'))['rating__avg']
                mechanic.save()
                messages.success(request, 'Your review has been posted!')
                return redirect('mechanics:mechanic_detail', pk=mechanic.pk)
            except Exception as e:
                messages.error(request, 'You have already reviewed this mechanic.')
    else:
        form = MechanicReviewForm()
    
    context = {
        'mechanic': mechanic,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'form': form,
    }
    return render(request, 'mechanics/mechanic_detail.html', context)


@login_required(login_url='accounts:login')
def add_mechanic(request):
    profile = UserProfile.objects.get(user=request.user)
    if profile.user_type != 'mechanic':
        messages.error(request, 'Only mechanics can add their profile.')
        return redirect('home')
    
    if hasattr(request.user, 'mechanic_profile'):
        messages.error(request, 'You already have a mechanic profile.')
        return redirect('mechanics:mechanic_edit')
    
    if request.method == 'POST':
        form = MechanicForm(request.POST, request.FILES)
        if form.is_valid():
            mechanic = form.save(commit=False)
            mechanic.user = request.user
            mechanic.save()
            messages.success(request, 'Your mechanic profile has been created!')
            return redirect('mechanics:mechanic_detail', pk=mechanic.pk)
    else:
        form = MechanicForm()
    
    context = {'form': form}
    return render(request, 'mechanics/add_mechanic.html', context)


@login_required(login_url='accounts:login')
def edit_mechanic(request):
    mechanic = get_object_or_404(Mechanic, user=request.user)
    
    if request.method == 'POST':
        form = MechanicForm(request.POST, request.FILES, instance=mechanic)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mechanic profile updated successfully!')
            return redirect('mechanics:mechanic_detail', pk=mechanic.pk)
    else:
        form = MechanicForm(instance=mechanic)
    
    context = {'form': form, 'mechanic': mechanic}
    return render(request, 'mechanics/edit_mechanic.html', context)
