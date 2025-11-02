from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from .models import Book, Borrow
from django.utils import timezone

def login_view(request):
    error = None
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('book_list')
        else:
            error = "Invalid username or password"
    return render(request, 'login.html', {'error': error})

@login_required
def book_list(request):
    books = Book.objects.all()
    return render(request, "book_list.html", {"books": books})

@login_required
def borrow_book(request, book_id):
    book = Book.objects.get(id=book_id)
    if book.available_copies > 0:
        Borrow.objects.create(user=request.user, book=book)
        book.available_copies -= 1
        book.save()
    return redirect("book_list")

@login_required
def return_book(request, borrow_id):
    borrow = Borrow.objects.get(id=borrow_id)
    if not borrow.returned:
        borrow.returned = True
        borrow.save()
        borrow.book.available_copies += 1
        borrow.book.save()
    return redirect("borrowed_books")

@login_required
def borrowed_books(request):
    borrows = Borrow.objects.filter(user=request.user, returned=False)
    return render(request, "borrowed_books.html", {"borrows": borrows})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')
