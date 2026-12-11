from datetime import date
from urllib import request
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import F
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from .forms import PostForm, RegisterForm
from .models import Post, Category
from django.contrib.auth import get_user_model

User = get_user_model()

def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = (profile_user.posts
             .filter(is_published=True)
             .select_related('category')
             .prefetch_related('tags'))
    return render(request, 'students/profile.html', {
        'profile_user': profile_user,
        'posts': posts,
    })

class PostListView(ListView):
    paginate_by = 5
    model = Post
    template_name = 'students/home.html'
    context_object_name = 'posts'

    def get_queryset(self):
        return (Post.objects
                .filter(is_published=True)
                .select_related('category', 'author')
                .prefetch_related('tags'))


class CategoryPostListView(PostListView):
    template_name = 'students/category.html'

    def get_queryset(self):
        self.category = get_object_or_404(Category, pk=self.kwargs.get('pk'))
        return super().get_queryset().filter(category=self.category)


    def context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        return context


class ProfileView(DetailView):
    model = User
    template_name = 'students/profile.html'
    context_object_name = 'profile'

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)
        context['posts'] = (
            Post.objects
            .filter(author=self.object, is_published=True)
            .select_related('category')
            .prefetch_related('tags')
        )

        return context


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk, is_published=True)
    Post.objects.filter(pk=pk).update(views=F('views') + 1)
    post.refresh_from_db()
    return render(request, 'students/post_detail.html', {'post': post})

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)   # объект создан, но ещё не сохранён
            post.author = request.user
            post.save()
            form.save_m2m()                  # сохраняем теги
            return redirect('post_detail', pk=post.pk)
    else:
        form = PostForm()
    return render(request, 'students/post_form.html', {'form': form})


@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        post.delete()
        return redirect('home')
    return render(request, 'students/post_confirm_delete.html', {'post': post})


def category_posts(request, pk):
    category = get_object_or_404(Category, pk=pk)
    posts = (
        Post.objects
        .filter(is_published=True, category=category)
        .select_related('category')
        .prefetch_related('tags')
    )
    return render(request, 'students/category.html', {
        'category': category,
        'posts': posts,
    })


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)      # сразу входим
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'students/register.html', {'form': form})


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(request, 'student/post_form.html', {'form': form})


def about(request):
    text = 'Im from Atyrau'
    return render(request, 'students/about.html', {'text': text})


def hello(request, name):

    return render(request, 'students/hello.html', {'name': name})


