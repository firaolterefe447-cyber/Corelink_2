from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib import messages
import re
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
# ------------------------------------------------------------------------------
# 1. THE NEXUS FEED (THE ULTIMATE DISCOVERY ENGINE)
# ------------------------------------------------------------------------------
import re
import operator
from functools import reduce
from django.db.models import Q, Case, When, F, Value, IntegerField
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator
from django.shortcuts import render
# Assuming CustomUser and ChatMessage are imported above in your file

import re
import operator
from functools import reduce

from django.shortcuts import render
from django.db.models import Q, F, Case, When, Value, IntegerField, Max
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


# IMPORTANT: Ensure your models are correctly imported here
# from your_app.models import CustomUser, ChatMessage

def nexus_feed(request):
    """
    The Master Network Discovery Engine.
    Combines Meritocratic Scoring, Semantic Synonyms, Deep ORM Matrix,
    and LinkedIn-style Power Operators (location:, skill:, "exact phrase").
    """
    query = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', 'ALL')

    # ==============================================================================
    # PHASE 1: THE BASE SHIELD & PREFETCHING
    # Hide Admin/Founders temporarily, and pre-load all profiles to prevent crashes.
    # CRITICAL PRIVACY UPDATE: Added is_public=True to hide stealth/private users.
    # ==============================================================================
    base_users = CustomUser.objects.filter(
        is_active=True,
        is_public=True
    ).exclude(
        role__in=['ADMIN', 'FOUNDER']  # Update 'FOUNDER' exclusion based on your actual business logic
    ).select_related(
        'visionary_profile',
        'expert_profile',
        'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # ==============================================================================
    # PHASE 2: THE MERITOCRATIC ALGORITHM (The Quality Score)
    # Users who put effort into their profiles naturally get an advantage.
    # ==============================================================================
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

    # ==============================================================================
    # PHASE 3: THE SUPER-SMART SEARCH TOKENIZER
    # ==============================================================================
    if query:
        # 1. Extract "Exact Phrases" (e.g., "Software Engineer")
        exact_phrases = re.findall(r'"([^"]*)"', query)

        # 2. Extract Power Operators (e.g., location:ethiopia, skill:react)
        location_tags = re.findall(r'location:([^\s]+)', query.lower())
        skill_tags = re.findall(r'skill:([^\s]+)', query.lower())

        # 3. Clean the query to leave only normal keywords
        cleaned_query = re.sub(r'"([^"]*)"', '', query)
        cleaned_query = re.sub(r'location:[^\s]+', '', cleaned_query, flags=re.IGNORECASE)
        cleaned_query = re.sub(r'skill:[^\s]+', '', cleaned_query, flags=re.IGNORECASE)
        cleaned_query = re.sub(r'[^\w\s]', '', cleaned_query).lower()

        base_words = [w for w in cleaned_query.split() if len(w) > 2]

        # 4. APPLY STRICT OPERATOR FILTERS FIRST
        # If they type location:addis, instantly banish anyone not in addis!
        for loc in location_tags:
            scored_users = scored_users.filter(
                Q(current_location__icontains=loc) |
                Q(visionary_profile__location__icontains=loc) |
                Q(expert_profile__location__icontains=loc)
            )

        for sk in skill_tags:
            scored_users = scored_users.filter(
                Q(expert_profile__skills__name__icontains=sk) |
                Q(visionary_profile__learning_targets__skill_name__icontains=sk) |
                Q(visionary_profile__field_of_interest__icontains=sk)
            )

        # 5. THE SYNONYM BRAIN (Expands the user's vocabulary automatically)
        SYNONYM_MATRIX = {
            'ai': ['artificial intelligence', 'machine learning', 'ml', 'deep learning', 'nlp', 'llm'],
            'dev': ['developer', 'engineer', 'programmer', 'coding', 'software', 'coder'],
            'frontend': ['react', 'vue', 'angular', 'ui', 'css', 'javascript', 'html', 'tailwind'],
            'backend': ['django', 'python', 'node', 'api', 'database', 'sql', 'postgresql', 'java', 'golang'],
            'design': ['designer', 'ui/ux', 'figma', 'creative', 'graphics', 'product design'],
            'startup': ['founder', 'entrepreneur', 'ceo', 'business', 'venture', 'co-founder'],
            'data': ['analytics', 'scientist', 'big data', 'analysis', 'statistics', 'powerbi'],
            'finance': ['fintech', 'accounting', 'investment', 'trading', 'crypto', 'blockchain']
        }

        expanded_words = set(base_words)
        for word in base_words:
            for key, synonyms in SYNONYM_MATRIX.items():
                if word == key or word in synonyms:
                    expanded_words.update(synonyms)
                    expanded_words.add(key)

        # Add exact phrases as single blocks to our search array
        expanded_words.update(exact_phrases)

        # ==============================================================================
        # PHASE 4: THE DEEP ORM MATRIX & WEIGHTED SCORING
        # CRITICAL FIX: Wrapped inside Max() to prevent duplicate rows via LEFT JOINs
        # ==============================================================================
        annotations = {}
        relevance_fields = []

        if expanded_words:
            for i, word in enumerate(expanded_words):
                # ⭐ +50 Pts (Direct Hits): Headlines, Names, Titles, Direct Skills
                high_key = f'match_high_{i}'
                annotations[high_key] = Max(Case(
                    When(
                        Q(full_name__icontains=word) |
                        Q(visionary_profile__headline__icontains=word) |
                        Q(visionary_profile__current_title__icontains=word) |
                        Q(expert_profile__headlines__title__icontains=word) |
                        Q(expert_profile__skills__name__icontains=word) |
                        Q(company_memberships__job_title__icontains=word),
                        then=Value(50)
                    ), default=Value(0), output_field=IntegerField()
                ))

                # ⭐ +30 Pts (Context Hits): Sectors, Interests, Past Job Roles
                med_key = f'match_med_{i}'
                annotations[med_key] = Max(Case(
                    When(
                        Q(visionary_profile__field_of_interest__icontains=word) |
                        Q(visionary_profile__learning_targets__skill_name__icontains=word) |
                        Q(expert_profile__experiences__role_title__icontains=word) |
                        Q(company_memberships__company__sector__icontains=word),
                        then=Value(30)
                    ), default=Value(0), output_field=IntegerField()
                ))

                # ⭐ +10 Pts (Deep Echoes): Bios, Mission Statements, Project Descriptions
                low_key = f'match_low_{i}'
                annotations[low_key] = Max(Case(
                    When(
                        Q(visionary_profile__bio_narrative__icontains=word) |
                        Q(visionary_profile__projects__name__icontains=word) |
                        Q(visionary_profile__projects__problem__icontains=word) |
                        Q(expert_profile__bio_narrative__icontains=word) |
                        Q(expert_profile__projects__title__icontains=word) |
                        Q(company_memberships__company__mission_stmt__icontains=word),
                        then=Value(10)
                    ), default=Value(0), output_field=IntegerField()
                ))

                relevance_fields.extend([high_key, med_key, low_key])

            # SUMMARIZE THE MATRIX
            # This safely adds up all the +50s, +30s, and +10s together
            total_relevance_expr = reduce(operator.add, (F(field) for field in relevance_fields))

            # HYBRID RANKING = Search Score + Profile Quality Score
            results = scored_users.annotate(**annotations).annotate(
                search_relevance=total_relevance_expr,
                absolute_score=F('search_relevance') + F('total_quality')
            ).filter(
                search_relevance__gt=0  # Hide people who scored a 0 on the search match
            ).order_by('-absolute_score', '-date_joined')

        else:
            # Fallback: If they only used location/skill filters but typed no normal words
            results = scored_users.order_by('-total_quality', '-date_joined')

    else:
        # ==============================================================================
        # PHASE 5: DEFAULT BROWSE MODE
        # No Search? Just show the highest quality profiles first.
        # ==============================================================================
        results = scored_users.order_by('-total_quality', '-date_joined')

    # APPLY ROLE TABS (Students, Experts, Founders)
    if role_filter and role_filter != 'ALL':
        results = results.filter(role=role_filter)

    # ==============================================================================
    # PHASE 6: ENDLESS FEED DEPLOYMENT
    # Use distinct() as a final safety net for the Database.
    # ==============================================================================
    results = results.distinct()

    # ROBUST PAGINATION IMPLEMENTATION
    paginator = Paginator(results, 500)  # Highly recommend reducing to 50/100 for load speed eventually
    page_number = request.GET.get('page')

    try:
        people_page = paginator.get_page(page_number)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page.
        people_page = paginator.get_page(1)
    except EmptyPage:
        # If page is out of range (e.g. 9999), deliver last page of results.
        people_page = paginator.get_page(paginator.num_pages)

    # THE NOTIFICATION BADGE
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