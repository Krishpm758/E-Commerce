from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.views import View

from shop.models import Category

from shop.models import Product

from shop.forms import SignupForm

from shop.forms import LoginForm

from shop.forms import CategoryForm, ProductForm, StockForm


# Create your views here.
class CategoryView(View):
    def get(self, request):
        c=Category.objects.all()
        context = {'categories': c}
        return render(request, 'category.html',context)

class ProductView(View):
    def get(self, request,i):
        c = Category.objects.get(id=i)
        context = {'category': c}
        return render(request, 'products.html',context)
    
class ProductDetailView(View):
    def get(self, request,i):
        p=Product.objects.get(id=i)
        context = {'product': p}
        return render(request, 'productdetail.html',context)
    
class Register(View):
    def post(self,request):
        form_instance=SignupForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:userlogin')
        else:
            print('error')
            return render(request,'register.html',{'form':form_instance})
    
    def get(self,request):
        form_instance=SignupForm()
        context = {'form': form_instance}
        return render(request, 'register.html',context)
    
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
   
class Login(View):
    def post(self,request):
        form_instance=LoginForm(request.POST)
        if form_instance.is_valid():
            u=form_instance.cleaned_data['username']
            p=form_instance.cleaned_data['password']
            user=authenticate(username=u,password=p)
            if user and user.is_superuser==True:
                login(request,user)
                return redirect('shop:category-list')
            elif user and user.is_superuser!=True:
                login(request, user)
                return redirect('shop:category-list')
            else:
                messages.error(request,'invalid credentials')
                return render(request,'login.html',{'form':form_instance})
        
    def get(self,request):
        form_instance=LoginForm()
        context = {'form': form_instance}
        return render(request, 'login.html',context)
    
class Logout(View):
    def get(self,request):
        logout(request)
        return redirect('shop:userlogin')
    
class AddCategory(View):
    def post(self,request):
        form_instance=CategoryForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:category-list')
        else:
            print('error')
            return render(request,'addcategory.html',{'form':form_instance})

    def get(self,request):
        form_instance=CategoryForm()
        context = {'form': form_instance}
        return  render(request,'addcategory.html',context)
    
class AddProduct(View):
    def post(self,request):
        form_instance=ProductForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:category-list')
        else:
            print('error')
            return render(request,'addproduct.html',{'form':form_instance})
    def get(self,request):
        form_instance=ProductForm()
        context = {'form': form_instance}
        return render(request,'addproduct.html',context)
    
class AddstockView(View):
    def post(self,request,i):
        p = Product.objects.get(id=i)
        form_instance=StockForm(request.POST,instance=p)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:category-list')
        else:
            print('error')
            return render(request,'addstock.html',{'form':form_instance})
        
    def get(self,request,i):
        p = Product.objects.get(id=i)
        form_instance=StockForm(instance=p)
        context = {'form': form_instance}
        return render(request,'addstock.html',context)