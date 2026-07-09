from django.http import Http404
from django.shortcuts import redirect, render
from django.core.paginator import Paginator
from blog.models import Post, Page
from django.db.models import Q
from django.views.generic.list import ListView
from django.contrib.auth.models import User
from typing import Any
from django.db.models.query import QuerySet
from django.views.generic.detail import DetailView


posts = list(range(1000))
PER_PAGE = 9


class IndexListView(ListView):
    model = Post
    queryset = Post.objects.get_is_published()
    template_name = 'blog/pages/index.html'
    context_object_name = 'posts'
    paginate_by = PER_PAGE

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'page_title': 'Home -',
        })

        return context


def _indexView(request):
    posts = Post.objects.get_is_published()

    paginator = Paginator(posts, PER_PAGE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'blog/pages/index.html',
        {
            'page_obj': page_obj,
            'page_title': 'Home -',
        }
    )


class CreatedByListView(IndexListView):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._temp_context: dict[str, Any] = {}

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self._temp_context['user']
        user_full_name = user.username

        if user.first_name:
            user_full_name = f'{user.first_name} {user.last_name}'
        page_title = 'Posts de ' + user_full_name + ' - '

        ctx.update({
            'page_title': page_title,
        })

        return ctx

    def get_queryset(self) -> QuerySet[Any]:
        qs = super().get_queryset()
        qs = qs.filter(created_by__pk=self._temp_context['user'].pk)
        return qs

    def get(self, request, *args, **kwargs):
        author_pk = self.kwargs.get('author_pk')
        user = User.objects.filter(pk=author_pk).first()

        if user is None:
            raise Http404()

        self._temp_context.update({
            'author_pk': author_pk,
            'user': user,
        })

        return super().get(request, *args, **kwargs)


def created_byView(request, author_pk):
    posts = Post.objects.get_is_published().filter(
        created_by__pk=author_pk
    )

    user_full_name = f'{posts[0].created_by.first_name} {posts[0].created_by.last_name}'

    paginator = Paginator(posts, PER_PAGE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'blog/pages/index.html',
        {
            'page_obj': page_obj,
            'page_title': f'Post de {user_full_name} -',
        }
    )


class CategoryListView(IndexListView):
    allow_empty = False

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            category__slug=self.kwargs.get('slug')
        )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page_title = f'Categoria: {self.object_list[0].category.name} -'
        context.update({
            'page_title': page_title,
        })
        return context

def _categoryView(request, slug):
    posts = Post.objects.get_is_published().filter(
        category__slug=slug,
    )

    paginator = Paginator(posts, PER_PAGE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'blog/pages/index.html',
        {
            'page_obj': page_obj,
            'page_title': f'Categoria: {posts[0].category.name} -',
        }
    )


class TagListView(IndexListView):
    # allow_empty = False

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            tags__slug=self.kwargs.get('slug')
        )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page_title = f'Tag: {self.object_list[0].tags.first().name} -'
        context.update({
            'page_title': page_title,
        })
        return context
    

def _tagView(request, slug):
    posts = Post.objects.get_is_published().filter(
        tags__slug=slug,
    )

    paginator = Paginator(posts, PER_PAGE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'blog/pages/index.html',
        {
            'page_obj': page_obj,
            'page_title': f'Tag: {posts[0].tags.first().name} -',
        }
    )


class SearchListView(IndexListView):
    # allow_empty = False
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._search_value = ''

    def setup(self, request, *args, **kwargs):
        self._search_value = request.GET.get('q').strip()
        return super().setup(request, *args, **kwargs)
    
    def get_queryset(self):
        queryset = super().get_queryset().filter(
            Q(title__icontains=self._search_value) |
            Q(excerpt__icontains=self._search_value) |
            Q(content__icontains=self._search_value)
        )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page_title = f'Search: {self._search_value} -'
        context.update({
            'page_title': page_title,
            'search_value': self._search_value,
        })
        return context
    
    def get(self, request, *args, **kwargs):
        if self._search_value == '':
            return redirect('blog:index')
        return super().get(request, *args, **kwargs)
    

def _searchView(request):
    search_value = request.GET.get('q', '').strip()
    posts = Post.objects.get_is_published().filter(
        Q(title__icontains=search_value) |
        Q(excerpt__icontains=search_value) |
        Q(content__icontains=search_value)
    )

    paginator = Paginator(posts, PER_PAGE)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'blog/pages/index.html',
        {
            'page_obj': page_obj,
            'search_value': search_value,
            'page_title': f'Search: {search_value[:15].title()} -',
        }
    )


class DetailPageView(DetailView):
    model = Page
    template_name = 'blog/pages/page.html'
    slug_field = 'slug'

    def get_queryset(self):
        queryset = super().get_queryset().filter(
            slug=self.kwargs.get('slug'),
            is_published=True
        )
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                'page_title': f'{self.object.title} -',
                
            }
        )
        return context


def _pageView(request, slug):
    page = Page.objects.get_is_published().filter(
        slug=slug,
    ).first()
    
    return render(
        request,
        'blog/pages/page.html',
        {
            'page': page,      
            'page_title': page.title,
        }
    )


class DetailPostView(DetailPageView):
    model = Post
    template_name = 'blog/pages/post.html'


def _postView(request, slug):
    post = Post.objects.get_is_published().filter(slug=slug).first()

    context = {
        'post': post,
        'page_title': f'{post.title} -',
    }

    return render(
        request,
        'blog/pages/post.html',
        context,
    )
