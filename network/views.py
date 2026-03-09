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
import re
from django.shortcuts import render
from django.db.models import Q, F, Case, When, Value, IntegerField, FloatField, ExpressionWrapper
from django.db.models.functions import Coalesce, Greatest
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth import get_user_model

# 🚀 THE 15/10 POSTGRESQL AI IMPORTS
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank, TrigramSimilarity
from django.contrib.postgres.aggregates import StringAgg

# Get your custom user model
CustomUser = get_user_model()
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
    THE TITAN ENGINE (v2.0)
    Features: FTS (Full Text Search), Linguistic Stemming, Typo Forgiveness (Trigrams),
    Google-style Websearch syntax, and String Flattening for Hyper-Speed.
    """
    query = request.GET.get('q', '').strip()
    role_filter = request.GET.get('role', 'ALL')

    # ==============================================================================
    # PHASE 1: THE BASE SHIELD & PREFETCHING
    # ==============================================================================
    # 1. Hide Admins/Founders
    # 2. Prefetch related profiles so the database doesn't crash from too many requests
    base_users = CustomUser.objects.filter(
        is_active=True,
        is_public=True
    ).exclude(
        role__in=['ADMIN', 'FOUNDER']
    ).select_related(
        'visionary_profile',
        'expert_profile',
        'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # ==============================================================================
    # PHASE 2: MERITOCRATIC QUALITY SCORE (Reward good profiles)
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

    if query:
        # ==============================================================================
        # PHASE 3: POWER OPERATORS & STRING COMPRESSION (The Speed Hack)
        # ==============================================================================
        # Look for advanced filters like location:addis or skill:react
        location_tags = re.findall(r'location:([^\s]+)', query.lower())
        skill_tags = re.findall(r'skill:([^\s]+)', query.lower())

        # Remove the tags from the main query so the AI doesn't get confused
        cleaned_query = re.sub(r'location:[^\s]+', '', query, flags=re.IGNORECASE)
        cleaned_query = re.sub(r'skill:[^\s]+', '', cleaned_query, flags=re.IGNORECASE).strip()

        # APPLY STRICT OPERATORS FIRST (If they asked for Addis, ONLY show Addis)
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

        if cleaned_query:
            # 🚀 MAGICAL SPEED HACK: StringAgg
            # Instead of the database duplicating users who have 5 skills,
            # this crushes all their skills and jobs into a single invisible paragraph!
            scored_users = scored_users.annotate(
                all_skills=StringAgg('expert_profile__skills__name', delimiter=' ', distinct=True),
                all_job_titles=StringAgg('company_memberships__job_title', delimiter=' ', distinct=True),
                all_company_sectors=StringAgg('company_memberships__company__sector', delimiter=' ', distinct=True)
            )

            # ==============================================================================
            # PHASE 4: THE HYBRID AI SEARCH MATRIX
            # ==============================================================================

            # 1. Linguistic Vector Search (Understands grammar, stemming, and weights)
            # Weight 'A' is the highest priority (Names, Headlines, Skills)
            # Weight 'B' is medium priority (Sectors, Interests)
            # Weight 'C' is low priority (Long Bio texts)
            search_vector = (
                    SearchVector('full_name', weight='A') +
                    SearchVector('visionary_profile__headline', weight='A') +
                    SearchVector('expert_profile__headlines__title', weight='A') +
                    SearchVector('all_skills', weight='A') +
                    SearchVector('all_job_titles', weight='A') +
                    SearchVector('visionary_profile__field_of_interest', weight='B') +
                    SearchVector('all_company_sectors', weight='B') +
                    SearchVector('visionary_profile__bio_narrative', weight='C') +
                    SearchVector('expert_profile__bio_narrative', weight='C')
            )

            # 'websearch' type allows users to type like Google: "React Developer" OR Python -Java
            search_query = SearchQuery(cleaned_query, search_type='websearch')

            # 2. Typo Forgiveness (Trigram Similarity)
            # If they spell "Phyton", it checks similarities across names and skills to forgive the typo.
            typo_forgiveness = Greatest(
                TrigramSimilarity('full_name', cleaned_query),
                TrigramSimilarity('all_skills', cleaned_query),
                TrigramSimilarity('visionary_profile__headline', cleaned_query),
                TrigramSimilarity('expert_profile__headlines__title', cleaned_query)
            )

            # 3. HYBRID MERGE & SCORING
            results = scored_users.annotate(
                search=search_vector,
                rank=SearchRank(search_vector, search_query),
                typo_score=typo_forgiveness,
            ).filter(
                # They must match EITHER via linguistic meaning OR have a typo match > 30%
                Q(search=search_query) | Q(typo_score__gt=0.3)
            ).annotate(
                # MATH: (Search Rank * 100) + (Typo match * 50) + Quality Score
                titan_score=ExpressionWrapper(
                    (F('rank') * 100.0) + (F('typo_score') * 50.0) + F('total_quality'),
                    output_field=FloatField()
                )
            ).order_by('-titan_score', '-date_joined')

        else:
            # Only tags were used (e.g., they typed "location:addis" but no actual words)
            results = scored_users.order_by('-total_quality', '-date_joined')
    else:
        # ==============================================================================
        # PHASE 5: Default Browse (No Search Query)
        # ==============================================================================
        results = scored_users.order_by('-total_quality', '-date_joined')

    # APPLY ROLE TABS
    if role_filter and role_filter != 'ALL':
        results = results.filter(role=role_filter)

    # Final safety net to remove any impossible database duplicates
    results = results.distinct()

    # ==============================================================================
    # PHASE 6: PAGINATION & CONTEXT
    # ==============================================================================
    paginator = Paginator(results, 48)  # 48 is divisible by 1, 2, 3, and 4 (perfect for grid layouts)
    page_number = request.GET.get('page')

    try:
        people_page = paginator.get_page(page_number)
    except PageNotAnInteger:
        people_page = paginator.get_page(1)
    except EmptyPage:
        people_page = paginator.get_page(paginator.num_pages)

    # Notifications Badge
    unread_count = 0
    if request.user.is_authenticated:
        # Ensure ChatMessage is imported if you are using it!
        # from chat.models import ChatMessage
        try:
            from chat.models import ChatMessage
            unread_count = ChatMessage.objects.filter(receiver=request.user, is_read=False).count()
        except ImportError:
            pass

    return render(request, 'network/nexus_feed.html', {
        'people': people_page,
        'search_query': query,
        'current_role': role_filter,
        'unread_msg_count': unread_count,
        'active_tab': 'people',
    })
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