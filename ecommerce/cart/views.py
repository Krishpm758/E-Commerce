from http.client import responses

from django.shortcuts import render,redirect
from django.views import View

from cart.models import Cart
from django.views.decorators.csrf import csrf_exempt
from shop.models import Product

from cart.forms import OrderForm
from django.contrib import messages
import razorpay

from cart.models import Order_items


# Create your views here.
class Addtocart(View):
    #add items to cart
    def get(self,request,i):
        p=Product.objects.get(id=i)
        u=request.user
        try:
            c=Cart.objects.get(user=u,product=p)   #check whether the product already placed by the current user
            c.quantity+=1                          # or checks whether the product is there in the cart table
            c.save()                               # if yes quantity increases by 1
        except:
            c=Cart.objects.create(user=u,product=p,quantity=1)  #else create a new cart record inside cart table 
            c.save()
        return redirect('cart:cartview')

class Cartview(View):
    #display items 
    def get(self, request):
        u=request.user
        c=Cart.objects.filter(user=u)       #filters the cart items selected by the current user
        total=0
        for i in c:
            total+=i.product.price*i.quantity 
        context={'cart':c,'total':total}
        return render(request,'cart.html',context)
    
class Cartdecrement(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        u=request.user
        try:
            c=Cart.objects.get(user=u,product=p)
            if(c.quantity>1):
                c.quantity-=1
                c.save()
            else:
                c.delete()
        except:
            pass
        return redirect('cart:cartview')
            
class Cartremove(View):
    def get(self, request, i):
        p = Product.objects.get(id=i)
        u = request.user
        try:
            c = Cart.objects.get(user=u, product=p)
            c.delete()
        except:
            pass
        return redirect('cart:cartview')

def checkout(c):
    stock = True
    for i in c:
        if i.product.stock<i.quantity:
            stock = False
            break
    else:
        stock = True
    return stock
import uuid
class Checkout(View):
    def post(self,request):
        form_instance = OrderForm(request.POST)
        if form_instance.is_valid():
            o = form_instance.save(commit=False)
            u=request.user
            o.user = u
            c=Cart.objects.filter(user=u)
            total=0
            for i in c:
                total+=i.product.price*i.quantity
            o.amount=total
            o.save()
            if (o.payment_method == "online"):
                #razorpay client connection
                client = razorpay.Client(auth=('rzp_test_RdwHzVzSDQ12Fe','ct7ElZnWwMdgAFntlpUp9maM'))
                print(client)
                #place order
                response_payment=client.order.create(dict(amount=total*100,currency='INR'))
                print(response_payment)
                id=response_payment['id']
                o.order_id=id
                o.save()
                context ={'payment':response_payment}
                return render(request, 'payment.html', context)
            else:   #order COD
                o.is_ordered = True  # after successfull completeion of order
                uid=uuid.uuid4().hex[:14]
                id='order_COD'+uid
                o.order_id=id
                o.save()
                # order items
                c = Cart.objects.filter(user=u)
                for i in c:
                    items = Order_items.objects.create(order=o, product=i.product, quantity=i.quantity)
                    items.save()
                    items.product.stock -= items.quantity
                    items.product.save()
                c.delete()
        return render(request,'payment.html')
        
    def get(self, request):
        u = request.user
        c = Cart.objects.filter(user=u)
        stock = checkout(c)
        form_instance = OrderForm()
        context = {'form': form_instance}
        if stock:
            return render(request,'checkoutform.html',context)
        else:
            messages.error(request,"Can't place order" )
            return render(request,'checkoutform.html',context)
        

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.models import User
from django.contrib.auth import login
from cart.models import Order

@method_decorator(csrf_exempt,name="dispatch")
class Payment_success(View):
    def post(self,request,i): #here i represents the username
        #to add current user into session again
        u=User.objects.get(username=i)
        login(request,u)
        response=request.POST
        print(response)
        id=response['razorpay_order_id']
        print(id)
        #order
        order=Order.objects.get(order_id=id)
        order.is_ordered=True #after successfull completeion of order
        order.save()
        #order items
        c=Cart.objects.filter(user=u)
        for i in c:
            o=Order_items.objects.create(order=order,product=i.product,quantity=i.quantity)
            o.save()
            o.product.stock-=o.quantity
            o.product.save()
        c.delete()
        return render(request,'payment_success.html')
    


class Orders(View):
    def get(self,request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context = {'orders':o}
        
        return render(request,'orders.html',context)
        
