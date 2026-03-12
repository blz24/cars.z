from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import SpareParts, SpareParts_Shop
from .forms import SparePartsForm, SparePartsShopForm, SparePartsSearchForm
from accounts.models import UserProfile


def spare_parts_list(request):
    parts = SpareParts.objects.all()
    form = SparePartsSearchForm(request.GET or None)
    
    if form.is_valid():
        if form.cleaned_data.get('search'):
            search = form.cleaned_data['search']
            parts = parts.filter(Q(name__icontains=search) | Q(brand__icontains=search))
        
        if form.cleaned_data.get('category'):
            parts = parts.filter(category=form.cleaned_data['category'])
        
        if form.cleaned_data.get('min_price'):
            parts = parts.filter(price__gte=form.cleaned_data['min_price'])
        
        if form.cleaned_data.get('max_price'):
            parts = parts.filter(price__lte=form.cleaned_data['max_price'])
    
    paginator = Paginator(parts, 12)
    page_number = request.GET.get('page')
    parts = paginator.get_page(page_number)
    
    context = {
        'parts': parts,
        'form': form,
    }
    return render(request, 'spareparts/spare_parts_list.html', context)


def spare_parts_detail(request, pk):
    part = get_object_or_404(SpareParts, pk=pk)
    shop = part.vendor.spare_parts_shop if hasattr(part.vendor, 'spare_parts_shop') else None
    
    context = {
        'part': part,
        'shop': shop,
    }
    return render(request, 'spareparts/spare_parts_detail.html', context)


def shop_list(request):
    shops = SpareParts_Shop.objects.all()
    paginator = Paginator(shops, 12)
    page_number = request.GET.get('page')
    shops = paginator.get_page(page_number)
    
    context = {'shops': shops}
    return render(request, 'spareparts/shop_list.html', context)


def shop_detail(request, pk):
    shop = get_object_or_404(SpareParts_Shop, pk=pk)
    parts = shop.vendor.spare_parts.all()
    
    context = {
        'shop': shop,
        'parts': parts,
    }
    return render(request, 'spareparts/shop_detail.html', context)


@login_required(login_url='accounts:login')
def add_spare_part(request):
    profile = UserProfile.objects.get(user=request.user)
    if profile.user_type != 'spare_parts_vendor':
        messages.error(request, 'Only spare parts vendors can add products.')
        return redirect('home')
    
    if request.method == 'POST':
        form = SparePartsForm(request.POST, request.FILES)
        if form.is_valid():
            part = form.save(commit=False)
            part.vendor = request.user
            part.save()
            messages.success(request, 'Spare part added successfully!')
            return redirect('spareparts:spare_parts_detail', pk=part.pk)
    else:
        form = SparePartsForm()
    
    context = {'form': form}
    return render(request, 'spareparts/add_spare_part.html', context)


@login_required(login_url='accounts:login')
def edit_spare_part(request, pk):
    part = get_object_or_404(SpareParts, pk=pk)
    
    if part.vendor != request.user:
        messages.error(request, 'You can only edit your own products.')
        return redirect('spareparts:spare_parts_detail', pk=part.pk)
    
    if request.method == 'POST':
        form = SparePartsForm(request.POST, request.FILES, instance=part)
        if form.is_valid():
            form.save()
            messages.success(request, 'Spare part updated successfully!')
            return redirect('spareparts:spare_parts_detail', pk=part.pk)
    else:
        form = SparePartsForm(instance=part)
    
    context = {'form': form, 'part': part}
    return render(request, 'spareparts/edit_spare_part.html', context)


@login_required(login_url='accounts:login')
def delete_spare_part(request, pk):
    part = get_object_or_404(SpareParts, pk=pk)
    
    if part.vendor != request.user:
        messages.error(request, 'You can only delete your own products.')
        return redirect('spareparts:spare_parts_detail', pk=part.pk)
    
    if request.method == 'POST':
        part.delete()
        messages.success(request, 'Spare part deleted successfully!')
        return redirect('spareparts:spare_parts_list')
    
    return render(request, 'spareparts/delete_spare_part.html', {'part': part})


@login_required(login_url='accounts:login')
def manage_shop(request):
    profile = UserProfile.objects.get(user=request.user)
    if profile.user_type != 'spare_parts_vendor':
        messages.error(request, 'Only spare parts vendors can manage a shop.')
        return redirect('home')
    
    try:
        shop = request.user.spare_parts_shop
        if request.method == 'POST':
            form = SparePartsShopForm(request.POST, request.FILES, instance=shop)
            if form.is_valid():
                form.save()
                messages.success(request, 'Shop updated successfully!')
                return redirect('spareparts:shop_detail', pk=shop.pk)
        else:
            form = SparePartsShopForm(instance=shop)
    except:
        if request.method == 'POST':
            form = SparePartsShopForm(request.POST, request.FILES)
            if form.is_valid():
                shop = form.save(commit=False)
                shop.vendor = request.user
                shop.save()
                messages.success(request, 'Shop created successfully!')
                return redirect('spareparts:shop_detail', pk=shop.pk)
        else:
            form = SparePartsShopForm()
    
    context = {'form': form}
    return render(request, 'spareparts/manage_shop.html', context)


@login_required(login_url='accounts:login')
def my_spare_parts(request):
    parts = SpareParts.objects.filter(vendor=request.user)
    paginator = Paginator(parts, 12)
    page_number = request.GET.get('page')
    parts = paginator.get_page(page_number)
    
    context = {'parts': parts}
    return render(request, 'spareparts/my_spare_parts.html', context)
