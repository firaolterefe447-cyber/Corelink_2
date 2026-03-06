from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib import messages
import re
import operator
from functools import reduce
from django.db.models import Q, Case, When, IntegerField, F, Value
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from accounts.models import CustomUser
from workspace.models import ChatMessage
import operator
from functools import reduce
from django.db.models import Q, Case, When, IntegerField, F, Value
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from accounts.models import CustomUser
from workspace.models import ChatMessage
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
import re
from django.db.models import Q, Case, When, IntegerField, F, Value
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from accounts.models import CustomUser
from workspace.models import ChatMessage  # Keep this for your inbox badge


# ------------------------------------------------------------------------------
# 1. THE NEXUS FEED (THE SMART PEOPLE DIRECTORY)
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# 1. THE NEXUS FEED (THE "MAGIC" DISCOVERY ENGINE)
# ------------------------------------------------------------------------------
def nexus_feed(request):
    """
    The Global People Discovery Engine.
    Features Semantic Synonyms, Weighted Keyword Scoring, and Hybrid Ranking.
    """
    query = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', 'ALL')

    # A. PREPARE BASE QUERY (Hide ADMIN and FOUNDER temporarily)
    base_users = CustomUser.objects.filter(is_active=True).exclude(role__in=['ADMIN', 'FOUNDER']).select_related(
        'visionary_profile',
        'expert_profile',
        'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # B. MERITOCRATIC BASE SCORING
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

    # C. THE "MAGIC" AI-LIKE SEARCH ENGINE
    if query:
        # 1. Clean input
        clean_query = re.sub(r'[^\w\s]', '', query).lower()
        base_words = [w for w in clean_query.split() if len(w) > 2]
        if not base_words:
            base_words = [query.lower()]

        # 2. THE SYNONYM BRAIN (Add your own industry buzzwords here over time!)
        SYNONYM_MATRIX = {
            'ai': ['artificial intelligence', 'machine learning', 'ml', 'deep learning'],
            'dev': ['developer', 'engineer', 'programmer', 'coding', 'software'],
            'frontend': ['react', 'vue', 'angular', 'ui', 'css'],
            'backend': ['django', 'python', 'node', 'api', 'database'],
            'design': ['designer', 'ui/ux', 'figma', 'creative'],
            'startup': ['founder', 'entrepreneur', 'ceo', 'business'],
            'data': ['analytics', 'scientist', 'big data', 'sql']
        }

        # Automatically expand the user's search with synonyms!
        expanded_words = set(base_words)
        for word in base_words:
            for key, synonyms in SYNONYM_MATRIX.items():
                if word == key or word in synonyms:
                    expanded_words.update(synonyms)
                    expanded_words.add(key)

        # 3. DYNAMIC WEIGHTED SCORING
        annotations = {}
        relevance_fields = []

        for i, word in enumerate(expanded_words):
            # +50 Pts: High Value Matches (Headline, Job Title, Specific Skills)
            high_key = f'match_high_{i}'
            annotations[high_key] = Case(
                When(
                    Q(visionary_profile__headline__icontains=word) |
                    Q(expert_profile__headlines__title__icontains=word) |
                    Q(expert_profile__skills__name__icontains=word) |
                    Q(company_memberships__job_title__icontains=word),
                    then=Value(50)
                ), default=Value(0), output_field=IntegerField()
            )

            # +30 Pts: Medium Value Matches (Sector, Field of Interest)
            med_key = f'match_med_{i}'
            annotations[med_key] = Case(
                When(
                    Q(visionary_profile__field_of_interest__icontains=word) |
                    Q(company_memberships__company__sector__icontains=word),
                    then=Value(30)
                ), default=Value(0), output_field=IntegerField()
            )

            # +10 Pts: Low Value Matches (Deep Bio, Mission Statements)
            low_key = f'match_low_{i}'
            annotations[low_key] = Case(
                When(
                    Q(visionary_profile__bio_narrative__icontains=word) |
                    Q(expert_profile__bio_narrative__icontains=word) |
                    Q(company_memberships__company__mission_stmt__icontains=word) |
                    Q(full_name__icontains=word),
                    then=Value(10)
                ), default=Value(0), output_field=IntegerField()
            )

            relevance_fields.extend([high_key, med_key, low_key])

        # 4. SUM IT ALL UP (Compile the Magic Score)
        if relevance_fields:
            # Safely add all the dynamic F() objects together
            total_relevance_expr = reduce(operator.add, (F(field) for field in relevance_fields))
        else:
            total_relevance_expr = Value(0, output_field=IntegerField())

        # 5. FILTER AND SORT (Hybrid Ranking!)
        results = scored_users.annotate(**annotations).annotate(
            search_relevance=total_relevance_expr,
            # HYBRID SCORE: Search Match Level + Quality of the Profile
            absolute_score=F('search_relevance') + F('total_quality')
        ).filter(
            search_relevance__gt=0  # Must match AT LEAST one thing
        ).order_by('-absolute_score', '-date_joined')

    else:
        # BROWSE MODE (No Search)
        results = scored_users.order_by('-total_quality', '-date_joined')

    # D. APPLY ROLE FILTER
    if role_filter and role_filter != 'ALL':
        results = results.filter(role=role_filter)

    # E. ENDLESS PAGINATION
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