from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib import messages
import re
from watson.models import SearchEntry
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.views.generic import CreateView, UpdateView, DeleteView, ListView, DetailView
from django.db.models import Prefetch
# --- ADD THESE IMPORTS AT THE TOP OF network/views.py ---
from django.db.models import Q, Case, When, IntegerField, F, Value
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from watson import search as watson
from accounts.models import CustomUser
# (Keep your existing imports like render, reverse_lazy, ChatMessage, etc.)
from .models import NetworkPost
from .forms import NetworkPostForm
from workspace.models import ChatMessage  # Preserving Inbox Badge Logic

# ------------------------------------------------------------------------------
# 1. THE NEXUS FEED (READ)
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# 1. THE NEXUS FEED (NOW THE PEOPLE DIRECTORY)
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# 1. THE NEXUS FEED (NOW THE PEOPLE DIRECTORY)
# ------------------------------------------------------------------------------
def nexus_feed(request):
    """
    The Global People Discovery Engine.
    Features a Forgiving "ChatGPT-style" Keyword Matrix.
    """
    query = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', 'ALL')

    # A. PREPARE THE BASE QUERY (Hide Admins and Founders temporarily)
    base_users = CustomUser.objects.filter(is_active=True).exclude(role__in=['ADMIN', 'FOUNDER']).select_related(
        'visionary_profile',
        'expert_profile',
        'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # B. THE MERITOCRATIC SCORING ALGORITHM
    scored_users = base_users.annotate(
        score_avatar=Case(When(avatar='', then=0), default=20, output_field=IntegerField()),
        score_verified=Case(When(is_verified=True, then=10), default=0, output_field=IntegerField()),
        admin_score=Coalesce(
            'visionary_profile__admin_rating',
            'expert_profile__admin_rating',
            'founder_profile__admin_rating',
            Value(0)
        ) * 10
    ).annotate(
        total_quality=F('score_avatar') + F('score_verified') + F('admin_score')
    )

    # C. THE "SMART" FORGIVING SEARCH ENGINE
    if query:
        # 1. Clean the input (remove special characters like @, #, !) and split into words
        clean_query = re.sub(r'[^\w\s]', '', query).lower()

        # 2. Ignore tiny words (like 'a', 'is', 'to') to make search hyper-accurate
        keywords = [word for word in clean_query.split() if len(word) > 2]
        if not keywords:
            keywords = [query.lower()]  # Fallback if they only typed 2 letters

        # 3. Search the hidden "Deep Vault" we created in Phase 2
        matched_user_ids = set()
        all_entries = SearchEntry.objects.filter(engine_slug='default')

        for word in keywords:
            # We use `icontains` so partial words match perfectly!
            # E.g. "engin" finds "engineer" and "engineering" across ALL tables!
            matching_ids = all_entries.filter(content__icontains=word).values_list('object_id', flat=True)
            matched_user_ids.update(matching_ids)

        # 4. Filter the users who matched AT LEAST ONE of the keywords
        results = scored_users.filter(id__in=matched_user_ids).order_by('-total_quality')

    else:
        # BROWSE MODE: No query, just show the best users first
        results = scored_users.order_by('-total_quality', '-date_joined')

    # D. APPLY ROLE FILTER
    if role_filter and role_filter != 'ALL':
        results = results.filter(role=role_filter)

    # E. PAGINATION (Endless Feed)
    paginator = Paginator(results, 500)
    page_number = request.GET.get('page')
    people_page = paginator.get_page(page_number)

    unread_count = 0
    if request.user.is_authenticated:
        unread_count = ChatMessage.objects.filter(receiver=request.user, is_read=False).count()

    context = {
        'people': people_page,
        'search_query': query,
        'current_role': role_filter,
        'unread_msg_count': unread_count,
        'active_tab': 'people',
    }

    return render(request, 'network/nexus_feed.html', context)
# ------------------------------------------------------------------------------
# 2. LIVE SIGNALS (THE OLD POSTS FEED)
# ------------------------------------------------------------------------------
def nexus_posts(request):
    """The Global Community Board for Live Posts."""
    # Highly optimized query fetching authors and their respective profiles
    posts = NetworkPost.objects.filter(is_active=True).select_related(
        'author__visionary_profile',
        'author__founder_profile',
        'author__expert_profile'
    ).order_by('-created_at')[:50]

    unread_count = 0
    if request.user.is_authenticated:
        unread_count = ChatMessage.objects.filter(
            receiver=request.user,
            is_read=False
        ).count()

    context = {
        'posts': posts,
        'unread_msg_count': unread_count,
    }
    return render(request, 'network/nexus_posts.html', context)

class NetworkPostDetailView(DetailView):
    """Deep dive page for a specific post."""
    model = NetworkPost
    template_name = 'network/signal_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        # Only active posts viewable, optimize author fetch
        return NetworkPost.objects.filter(is_active=True).select_related(
            'author__visionary_profile',
            'author__founder_profile',
            'author__expert_profile'
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = "View Initiative"
        return ctx


class MyNetworkPostListView(LoginRequiredMixin, ListView):
    """Dashboard for a user to manage all their past posts."""
    model = NetworkPost
    template_name = 'network/my_signals.html'
    context_object_name = 'posts'

    def get_queryset(self):
        # Fetch all posts (active and inactive) for logged-in user
        return NetworkPost.objects.filter(author=self.request.user).order_by('-created_at')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = "My Initiatives"
        return ctx

# ------------------------------------------------------------------------------
# 2. CREATE POST (WRITE)
# ------------------------------------------------------------------------------
class NetworkPostCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = NetworkPost
    form_class = NetworkPostForm
    template_name = 'network/signal_form.html'
    success_url = reverse_lazy('nexus_feed')
    success_message = "Your initiative has been broadcasted to the Nexus!"

    def form_valid(self, form):
        form.instance.author = self.request.user
        # Optional: Auto-archive user's older posts to keep feed clean
        NetworkPost.objects.filter(author=self.request.user, is_active=True).update(is_active=False)
        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = "Broadcast an Initiative"
        return ctx

# ------------------------------------------------------------------------------
# 3. UPDATE POST (EDIT)
# ------------------------------------------------------------------------------
class NetworkPostUpdateView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    model = NetworkPost
    form_class = NetworkPostForm
    template_name = 'network/signal_form.html'
    success_url = reverse_lazy('nexus_feed')
    success_message = "Your initiative has been updated."

    def test_func(self):
        """Security: Only the author can edit their post."""
        post = self.get_object()
        return self.request.user == post.author

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = "Edit your Initiative"
        ctx['is_edit'] = True
        return ctx

# ------------------------------------------------------------------------------
# 4. DELETE POST
# ------------------------------------------------------------------------------
class NetworkPostDeleteView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    model = NetworkPost
    template_name = 'network/signal_confirm_delete.html'
    success_url = reverse_lazy('nexus_feed')
    success_message = "Initiative permanently removed."

    def test_func(self):
        """Security: Only the author can delete their post."""
        return self.request.user == self.get_object().author