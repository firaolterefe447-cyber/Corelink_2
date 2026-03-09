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

import re
import operator
from functools import reduce
from django.shortcuts import render
from django.db.models import Q, F, Case, When, Value, IntegerField, Max
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth import get_user_model

CustomUser = get_user_model()

import re
import operator
from functools import reduce
from django.shortcuts import render
from django.db.models import Q, F, Case, When, Value, IntegerField, Max
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth import get_user_model

CustomUser = get_user_model()


# ==============================================================================
# 🧠 THE PURE-PYTHON NLP ENGINE (The "20/10" Brain)
# ==============================================================================
class SearchOracleNLP:
    """
    A custom Natural Language Processing pipeline built in pure Python.
    Outsmarts standard SQL databases by predicting user intent, fixing typos,
    and expanding semantics BEFORE hitting the database.
    """

    # 1. NOISE CANCELLATION (Stop Words)
    STOP_WORDS = {
        'looking', 'for', 'a', 'an', 'the', 'with', 'who', 'knows', 'can',
        'do', 'in', 'and', 'or', 'to', 'i', 'need', 'want', 'someone', 'expert'
    }

    # 2. AUTO-CORRECT DICTIONARY (Typo Forgiveness)
    TYPO_FIXES = {
        'phyton': 'python', 'pyton': 'python',
        'javasript': 'javascript', 'js': 'javascript',
        'reac': 'react', 'raect': 'react',
        'fluter': 'flutter', 'fluttr': 'flutter',
        'anglar': 'angular', 'machiene': 'machine',
        'backend': 'back-end', 'frontend': 'front-end',
        'devlopr': 'developer', 'enginer': 'engineer'
    }

    # 3. SEMANTIC SYNONYM MATRIX (Concept Expansion)
    SYNONYMS = {
        'ai': ['artificial intelligence', 'machine learning', 'ml', 'deep learning', 'nlp', 'llm', 'chatgpt'],
        'dev': ['developer', 'engineer', 'programmer', 'coding', 'software', 'coder'],
        'frontend': ['react', 'vue', 'angular', 'ui', 'css', 'javascript', 'html', 'tailwind'],
        'backend': ['django', 'python', 'node', 'api', 'database', 'sql', 'postgresql', 'java', 'golang'],
        'design': ['designer', 'ui/ux', 'figma', 'creative', 'graphics', 'product design'],
        'startup': ['founder', 'entrepreneur', 'ceo', 'business', 'venture', 'co-founder'],
        'data': ['analytics', 'scientist', 'big data', 'analysis', 'statistics', 'powerbi'],
        'finance': ['fintech', 'accounting', 'investment', 'trading', 'crypto', 'blockchain'],
        'mobile': ['ios', 'android', 'flutter', 'react native', 'swift', 'kotlin'],
        'cloud': ['aws', 'azure', 'gcp', 'devops', 'docker', 'kubernetes']
    }

    @classmethod
    def expand_suffixes(cls, word):
        """Predicts variations of a word (e.g., 'designing' -> 'designer', 'design')"""
        variations = {word}
        if word.endswith('ing'):
            variations.add(word[:-3])  # designing -> design
            variations.add(word[:-3] + 'er')  # designing -> designer
        elif word.endswith('er'):
            variations.add(word[:-2])  # developer -> develop
            variations.add(word[:-2] + 'ing')  # developer -> developing
        return list(variations)

    @classmethod
    def process_query(cls, raw_query):
        """Passes the raw text through the AI pipeline."""
        query = raw_query.lower().strip()

        # Extract power tags and exact quotes
        exact_phrases = re.findall(r'"([^"]*)"', query)
        locations = re.findall(r'location:([^\s]+)', query)
        skills = re.findall(r'skill:([^\s]+)', query)

        # Clean string
        cleaned = re.sub(r'"([^"]*)"', '', query)
        cleaned = re.sub(r'location:[^\s]+', '', cleaned)
        cleaned = re.sub(r'skill:[^\s]+', '', cleaned)
        cleaned = re.sub(r'[^\w\s-]', '', cleaned)  # Keep dashes for "front-end"

        final_words = set()
        for word in cleaned.split():
            if len(word) <= 2 and word not in ['ai', 'ml', 'js', 'ui', 'ux']:
                continue
            if word in cls.STOP_WORDS:
                continue

            # Apply Auto-Correct
            word = cls.TYPO_FIXES.get(word, word)

            # Apply Suffix Prediction
            predicted_words = cls.expand_suffixes(word)

            # Apply Synonyms
            for pw in predicted_words:
                final_words.add(pw)
                for key, syn_list in cls.SYNONYMS.items():
                    if pw == key or pw in syn_list:
                        final_words.update(syn_list)
                        final_words.add(key)

        final_words.update(exact_phrases)
        return list(final_words), locations, skills


# ==============================================================================
# 🚀 THE MAIN VIEW ENGINE
# ==============================================================================
import re
import difflib
import operator
from functools import reduce
from django.shortcuts import render
from django.db.models import Q, F, Case, When, Value, IntegerField, Max
from django.db.models.functions import Coalesce
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth import get_user_model
from django.contrib.postgres.aggregates import StringAgg

CustomUser = get_user_model()


# ==============================================================================
# 🧠 THE 100/10 QUANTUM AI ENGINE (PURE PYTHON)
# ==============================================================================
class QuantumSearchAI:
    """
    100% Free, zero-dependency AI using Python's native sequence matching.
    Understands human intent, fixes typos automatically, and expands concepts.
    """

    # 1. THE NOISE FILTER (Words the AI will ignore)
    STOP_WORDS = {
        'i', 'need', 'want', 'looking', 'for', 'a', 'an', 'the', 'who', 'knows',
        'can', 'someone', 'help', 'me', 'build', 'create', 'make', 'with', 'and', 'or', 'in'
    }

    # 2. THE TYPO DICTIONARY (What the AI compares misspelled words against)
    KNOWN_VOCABULARY = [
        'python', 'javascript', 'django', 'react', 'flutter', 'backend', 'frontend',
        'developer', 'engineer', 'designer', 'figma', 'startup', 'founder', 'data',
        'analytics', 'marketing', 'sales', 'finance', 'accounting', 'ui', 'ux',
        'machine learning', 'artificial intelligence', 'mobile', 'web', 'app', 'node'
    ]

    # 3. THE INTENT MATRIX (Translates "Human sentences" into "Tech Skills")
    INTENT_MAPPING = {
        'mobile app': ['flutter', 'react native', 'ios', 'android', 'swift', 'kotlin'],
        'website': ['frontend', 'react', 'django', 'html', 'css', 'javascript', 'web'],
        'design': ['figma', 'ui', 'ux', 'designer', 'creative', 'graphics'],
        'money': ['finance', 'accounting', 'fintech', 'investment'],
        'startup': ['founder', 'business', 'entrepreneur', 'co-founder'],
        'ai': ['machine learning', 'artificial intelligence', 'data', 'nlp', 'llm'],
        'data': ['analytics', 'statistics', 'powerbi', 'scientist']
    }

    @classmethod
    def analyze_intent(cls, raw_query):
        """The core brain function."""
        query = raw_query.lower().strip()

        # Capture exact quotes (e.g. "Software Engineer") and power tags (location:addis)
        exact_phrases = re.findall(r'"([^"]*)"', query)
        locations = re.findall(r'location:([^\s]+)', query)
        skills = re.findall(r'skill:([^\s]+)', query)

        # Clean up the string to process normal words
        cleaned = re.sub(r'"([^"]*)"', '', query)
        cleaned = re.sub(r'location:[^\s]+', '', cleaned)
        cleaned = re.sub(r'skill:[^\s]+', '', cleaned)
        cleaned = re.sub(r'[^\w\s]', '', cleaned)

        # 1. CHECK FOR SENTENCE INTENT (e.g., "mobile app")
        expanded_keywords = set(exact_phrases)
        for phrase, tech_stack in cls.INTENT_MAPPING.items():
            if phrase in query:
                expanded_keywords.update(tech_stack)

        # 2. PROCESS INDIVIDUAL WORDS & FIX TYPOS
        for word in cleaned.split():
            if len(word) <= 2 and word not in ['ai', 'ui', 'ux', 'ml', 'js']:
                continue
            if word in cls.STOP_WORDS:
                continue

            # 🪄 MAGICAL TYPO FIXER: difflib built into Python
            # If they type "pyhton", it finds "python" with 75% accuracy
            corrected_word = word
            close_matches = difflib.get_close_matches(word, cls.KNOWN_VOCABULARY, n=1, cutoff=0.75)
            if close_matches:
                corrected_word = close_matches[0]

            # Add the corrected word
            expanded_keywords.add(corrected_word)

            # Also check if this single corrected word triggers an intent
            if corrected_word in cls.INTENT_MAPPING:
                expanded_keywords.update(cls.INTENT_MAPPING[corrected_word])

        return list(expanded_keywords), locations, skills


# ==============================================================================
# 🚀 THE VIEW ENGINE
# ==============================================================================
def nexus_feed(request):
    raw_query = request.GET.get('q', '')
    role_filter = request.GET.get('role', 'ALL')

    # 1. BASE SHIELD
    base_users = CustomUser.objects.filter(
        is_active=True, is_public=True
    ).exclude(
        role__in=['ADMIN', 'FOUNDER']
    ).select_related(
        'visionary_profile', 'expert_profile', 'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # 2. MERITOCRATIC QUALITY SCORING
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

    if raw_query:
        # 3. 🧠 SEND QUERY TO THE PYTHON QUANTUM ENGINE
        search_words, loc_tags, skill_tags = QuantumSearchAI.analyze_intent(raw_query)

        # Apply strict tags
        for loc in loc_tags:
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

        # 4. THE CARTESIAN SPEED SHIELD
        if search_words:
            # Safely compress everything to prevent database duplication glitches
            scored_users = scored_users.annotate(
                all_skills=StringAgg('expert_profile__skills__name', delimiter=' ', distinct=True),
                all_job_titles=StringAgg('company_memberships__job_title', delimiter=' ', distinct=True),
                all_company_sectors=StringAgg('company_memberships__company__sector', delimiter=' ', distinct=True)
            )

            annotations = {}
            relevance_fields = []

            for i, word in enumerate(search_words):
                # 🏆 Level 1: Core Identity (Names, Headlines, Skills) -> 100 Pts
                high_key = f'match_high_{i}'
                annotations[high_key] = Max(Case(
                    When(
                        Q(full_name__icontains=word) |
                        Q(visionary_profile__headline__icontains=word) |
                        Q(expert_profile__headlines__title__icontains=word) |
                        Q(all_skills__icontains=word) |
                        Q(all_job_titles__icontains=word),
                        then=Value(100)
                    ), default=Value(0), output_field=IntegerField()
                ))

                # 🥇 Level 2: Context (Sectors, Interests) -> 50 Pts
                med_key = f'match_med_{i}'
                annotations[med_key] = Max(Case(
                    When(
                        Q(visionary_profile__field_of_interest__icontains=word) |
                        Q(visionary_profile__current_title__icontains=word) |
                        Q(all_company_sectors__icontains=word) |
                        Q(expert_profile__experiences__role_title__icontains=word),
                        then=Value(50)
                    ), default=Value(0), output_field=IntegerField()
                ))

                # 🥈 Level 3: Long Text (Bios, Missions, Projects) -> 10 Pts
                low_key = f'match_low_{i}'
                annotations[low_key] = Max(Case(
                    When(
                        Q(visionary_profile__bio_narrative__icontains=word) |
                        Q(visionary_profile__right_now__icontains=word) |
                        Q(expert_profile__bio_narrative__icontains=word) |
                        Q(founder_profile__mission_stmt__icontains=word),
                        then=Value(10)
                    ), default=Value(0), output_field=IntegerField()
                ))

                relevance_fields.extend([high_key, med_key, low_key])

            # Sum the total scores together safely
            total_relevance_expr = reduce(operator.add, (F(field) for field in relevance_fields))

            # Apply points and sort
            results = scored_users.annotate(**annotations).annotate(
                search_relevance=total_relevance_expr,
                absolute_score=F('search_relevance') + F('total_quality')
            ).filter(
                search_relevance__gt=0
            ).order_by('-absolute_score', '-date_joined')

        else:
            results = scored_users.order_by('-total_quality', '-date_joined')
    else:
        results = scored_users.order_by('-total_quality', '-date_joined')

    # 5. FINAL CLEANUP & PAGINATION
    if role_filter and role_filter != 'ALL':
        results = results.filter(role=role_filter)

    results = results.distinct()

    paginator = Paginator(results, 48)
    page_number = request.GET.get('page')
    try:
        people_page = paginator.get_page(page_number)
    except PageNotAnInteger:
        people_page = paginator.get_page(1)
    except EmptyPage:
        people_page = paginator.get_page(paginator.num_pages)

    # Notification logic
    unread_count = 0
    if request.user.is_authenticated:
        try:
            from chat.models import ChatMessage
            unread_count = ChatMessage.objects.filter(receiver=request.user, is_read=False).count()
        except ImportError:
            pass

    return render(request, 'network/nexus_feed.html', {
        'people': people_page,
        'search_query': raw_query,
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