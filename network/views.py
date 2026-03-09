# ==============================================================================
# STANDARD LIBRARY
# ==============================================================================
import re
import difflib
import operator
from functools import reduce

# ==============================================================================
# DJANGO IMPORTS
# ==============================================================================
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import (
    Q, F, Case, When, Value, IntegerField, FloatField, Max, ExpressionWrapper, Prefetch
)
from functools import lru_cache, reduce
import operator
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank, TrigramSimilarity
from django.contrib.postgres.aggregates import StringAgg
from django.db.models.functions import Coalesce, Greatest
from django.views.generic import CreateView, UpdateView, DeleteView, ListView, DetailView

# ==============================================================================
# POSTGRESQL & THIRD-PARTY IMPORTS
# ==============================================================================
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank, TrigramSimilarity
from django.contrib.postgres.aggregates import StringAgg
from watson import search as watson
from watson.models import SearchEntry

# ==============================================================================
# LOCAL APP IMPORTS
# ==============================================================================
from workspace.models import ChatMessage  # Preserving Inbox Badge Logic
from .models import NetworkPost
from .forms import NetworkPostForm

# Get the custom user model safely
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
        'ai':['artificial intelligence', 'machine learning', 'ml', 'deep learning', 'nlp', 'llm', 'chatgpt'],
        'dev': ['developer', 'engineer', 'programmer', 'coding', 'software', 'coder'],
        'frontend':['react', 'vue', 'angular', 'ui', 'css', 'javascript', 'html', 'tailwind'],
        'backend':['django', 'python', 'node', 'api', 'database', 'sql', 'postgresql', 'java', 'golang'],
        'design':['designer', 'ui/ux', 'figma', 'creative', 'graphics', 'product design'],
        'startup':['founder', 'entrepreneur', 'ceo', 'business', 'venture', 'co-founder'],
        'data':['analytics', 'scientist', 'big data', 'analysis', 'statistics', 'powerbi'],
        'finance':['fintech', 'accounting', 'investment', 'trading', 'crypto', 'blockchain'],
        'mobile':['ios', 'android', 'flutter', 'react native', 'swift', 'kotlin'],
        'cloud':['aws', 'azure', 'gcp', 'devops', 'docker', 'kubernetes']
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
            if len(word) <= 2 and word not in['ai', 'ml', 'js', 'ui', 'ux']:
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
# 🧠 THE 100/10 QUANTUM AI ENGINE (PURE PYTHON)
# ==============================================================================
# ==============================================================================
# IMPORTS REQUIRED FOR THE MAGIC (Put these at the top of your views.py)
# ==============================================================================
# ==============================================================================
# 🚀 THE 50/10 ENGINE IMPORTS (Top of views.py)
# ==============================================================================
# ==============================================================================
# 🚀 PURE CORE ENGINE IMPORTS (NO EXTENSIONS REQUIRED)
# ==============================================================================
import re
import difflib
import operator
from functools import reduce, lru_cache
from datetime import timedelta

from django.shortcuts import render
from django.utils import timezone
from django.db.models import Q, F, Case, When, Value, IntegerField, FloatField, ExpressionWrapper
from django.db.models.functions import Coalesce, Greatest, Cast, Now, ExtractDay
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth import get_user_model

# Standard Postgres features (Built-in, requires NO extensions)
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from django.contrib.postgres.aggregates import StringAgg

CustomUser = get_user_model()


# ==============================================================================
# 🧠 THE 50/10 ORACLE AI: "THE HR RECRUITER" (PYTHON RAM CACHED)
# ==============================================================================
class QuantumSearchAI:
    """
    Zero-latency NLP pipeline. Reads human intent, constraints, and local slang.
    Requires ZERO external database extensions.
    """

    STOP_WORDS = {
        'i', 'need', 'want', 'looking', 'for', 'a', 'an', 'the', 'who', 'knows',
        'can', 'someone', 'help', 'me', 'with', 'and', 'or', 'in', 'to'
    }

    # 🌍 Ethiopian/Pan-African & Tech Slang Dictionary
    TYPO_FIXES = {
        'phyton': 'python', 'javasript': 'javascript', 'reac': 'react', 'fluter': 'flutter',
        'devlopr': 'developer', 'enginer': 'engineer', 'adis': 'addis', 'abeba': 'ababa',
        'sheger': 'addis ababa', 'finfinne': 'addis ababa', 'ninja': 'expert', 'guru': 'expert',
        'tewdros': 'tewodros', 'yosef': 'yoseph'  # Catch common Ethiopian spelling variations
    }

    # 🧠 Semantic Matrix: Translates Human Goals into Tech Stacks
    INTENT_MAPPING = {
        'build an app': ['flutter', 'react native', 'ios', 'android', 'mobile'],
        'build a website': ['frontend', 'react', 'django', 'html', 'css', 'javascript'],
        'design a logo': ['figma', 'illustrator', 'photoshop', 'ui/ux', 'brand', 'designer'],
        'need funding': ['investor', 'venture capital', 'angel', 'finance', 'startup'],
        'money': ['finance', 'accounting', 'fintech', 'investment', 'capital', 'chapa', 'telebirr'],
        'fintech': ['finance', 'payment', 'gateway', 'banking', 'crypto', 'chapa', 'telebirr', 'cbe'],
        'startup': ['founder', 'business', 'entrepreneur', 'co-founder', 'ceo', 'incubator'],
        'ai': ['machine learning', 'artificial intelligence', 'data', 'nlp', 'llm', 'deep learning'],
        'addis ababa': ['addis', 'ababa', 'aa', 'sheger', 'ethiopia', 'finfinne']
    }

    @classmethod
    @lru_cache(maxsize=8192)  # ⚡ 0.000001s memory cache response time
    def analyze_intent(cls, raw_query):
        query = raw_query.lower().strip()

        # 🕵️‍♂️ 1. BEHAVIORAL CONSTRAINTS
        exp_match = re.search(r'(\d+)\+?\s*(years|yrs|yr)', query)
        min_experience = int(exp_match.group(1)) if exp_match else None

        is_hiring = any(word in query for word in ['hire', 'hiring', 'job', 'freelance', 'contract'])
        is_senior = any(word in query for word in ['senior', 'lead', 'expert', 'director', 'manager'])
        is_junior = any(word in query for word in ['junior', 'intern', 'fresher', 'student', 'entry'])

        # 2. EXTRACT TAGS
        exact_phrases = re.findall(r'"([^"]*)"', query)
        locations = re.findall(r'location:([^\s]+)', query)
        skills = re.findall(r'skill:([^\s]+)', query)

        # 3. CLEAN UP
        cleaned = re.sub(r'"([^"]*)"|location:[^\s]+|skill:[^\s]+|\d+\+?\s*(years|yrs|yr)|[^\w\s]', '', query)

        expanded_keywords = set(exact_phrases)
        search_locations = set(locations)

        # 4. SENTENCE INTENT
        for phrase, tech_stack in cls.INTENT_MAPPING.items():
            if phrase in query:
                expanded_keywords.update(tech_stack)
                if phrase == 'addis ababa':
                    search_locations.update(tech_stack)

        # 5. QUANTUM WORD PROCESSING
        for word in cleaned.split():
            if len(word) <= 2 and word not in ['ai', 'ui', 'ux', 'ml', 'js', 'aa']:
                continue
            if word in cls.STOP_WORDS:
                continue

            word = cls.TYPO_FIXES.get(word, word)
            close_matches = difflib.get_close_matches(word, list(cls.TYPO_FIXES.values()) + ['django', 'developer',
                                                                                             'engineer', 'react',
                                                                                             'python', 'javascript'],
                                                      n=1, cutoff=0.75)
            if close_matches:
                word = close_matches[0]

            expanded_keywords.add(word)
            if word in cls.INTENT_MAPPING:
                expanded_keywords.update(cls.INTENT_MAPPING[word])

        return (
            " ".join(expanded_keywords),
            list(search_locations),
            skills,
            min_experience,
            is_hiring,
            is_senior,
            is_junior
        )


# ==============================================================================
# 🌍 THE NO-EXTENSION NEXUS FEED
# ==============================================================================
def nexus_feed(request):
    raw_query = request.GET.get('q', '')
    role_filter = request.GET.get('role', 'ALL')

    base_users = CustomUser.objects.filter(
        is_active=True, is_public=True
    ).exclude(
        role__in=['ADMIN', 'FOUNDER']
    ).select_related(
        'visionary_profile', 'expert_profile', 'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # 💎 1. TEMPORAL GRAVITY & QUALITY MATH
    scored_users = base_users.annotate(
        score_avatar=Case(When(avatar='', then=0), default=20, output_field=FloatField()),
        score_verified=Case(When(is_verified=True, then=15), default=0, output_field=FloatField()),

        days_inactive=ExtractDay(Now() - Coalesce(F('last_login'), F('date_joined'))),
        freshness_boost=Greatest(Value(0.0), Value(15.0) - Cast(F('days_inactive'), FloatField()) / 2.0),

        admin_score=Cast(Coalesce(
            'visionary_profile__admin_rating',
            'expert_profile__admin_rating',
            'founder_profile__admin_rating',
            Value(0)
        ) * 10, FloatField())
    ).annotate(
        total_quality=F('score_avatar') + F('score_verified') + F('admin_score') + F('freshness_boost')
    )

    if raw_query:
        # 🧠 2. AWAKEN THE PYTHON ORACLE
        search_string, loc_tags, skill_tags, min_experience, is_hiring, is_senior, is_junior = QuantumSearchAI.analyze_intent(
            raw_query)

        # --- THE INVISIBLE HR CONSTRAINTS ---
        for loc in loc_tags:
            scored_users = scored_users.filter(
                Q(current_location__icontains=loc) |
                Q(visionary_profile__location__icontains=loc) |
                Q(expert_profile__location__icontains=loc)
            )
        for sk in skill_tags:
            scored_users = scored_users.filter(
                Q(expert_profile__skills__name__icontains=sk) |
                Q(visionary_profile__learning_targets__skill_name__icontains=sk)
            )

        if min_experience:
            scored_users = scored_users.filter(expert_profile__years_experience__gte=min_experience)
        elif is_senior:
            scored_users = scored_users.filter(expert_profile__years_experience__gte=3)
        elif is_junior:
            scored_users = scored_users.filter(Q(expert_profile__years_experience__lte=2) | Q(role='VISIONARY'))

        if is_hiring:
            scored_users = scored_users.filter(
                Q(expert_profile__collaboration_status='OPEN') |
                Q(visionary_profile__collaboration_status='OPEN')
            )

        # 🚀 3. THE "NO-EXTENSION" SPEED SHIELD
        if search_string:
            # Flatten one-to-many relationships
            scored_users = scored_users.annotate(
                all_skills=StringAgg('expert_profile__skills__name', delimiter=' ', distinct=True),
                all_job_titles=StringAgg('company_memberships__job_title', delimiter=' ', distinct=True),
                all_company_sectors=StringAgg('company_memberships__company__sector', delimiter=' ', distinct=True),
                all_headlines=StringAgg('expert_profile__headlines__title', delimiter=' ', distinct=True),
                all_exp_roles=StringAgg('expert_profile__experiences__role_title', delimiter=' ', distinct=True)
            )

            # Core Built-in Postgres Full-Text Search
            search_vector = (
                    SearchVector('visionary_profile__headline', weight='A') +
                    SearchVector('all_headlines', weight='A') +
                    SearchVector('all_skills', weight='A') +
                    SearchVector('visionary_profile__current_title', weight='B') +
                    SearchVector('all_job_titles', weight='B') +
                    SearchVector('all_company_sectors', weight='B') +
                    SearchVector('all_exp_roles', weight='B') +
                    SearchVector('visionary_profile__bio_narrative', weight='C') +
                    SearchVector('expert_profile__bio_narrative', weight='C')
            )
            db_query = SearchQuery(search_string, search_type='websearch')

            # 🪄 RESONANCE MATH (Replaces Trigram Extension!)
            # Uses built-in Regular Expressions & Contains for dynamic scoring.
            clean_query_word = raw_query.split()[0].lower() if raw_query else ""

            results = scored_users.annotate(
                text_rank=Cast(SearchRank(search_vector, db_query) * 100, FloatField()),

                # Dynamic Name & Title Resonance (No Trigram Needed!)
                resonance_score=Case(
                    # 50 Pts: Exact Word Boundary Match on Name using regex
                    When(full_name__iregex=fr'\b{clean_query_word}\b', then=Value(50.0)),
                    # 25 Pts: Partial Match on Name
                    When(full_name__icontains=clean_query_word, then=Value(25.0)),
                    # 10 Pts: Mentioned in their main title
                    When(visionary_profile__headline__icontains=clean_query_word, then=Value(10.0)),
                    default=Value(0.0),
                    output_field=FloatField()
                )

            ).annotate(
                # The Ultimate No-Extension Power Formula
                absolute_score=ExpressionWrapper(
                    F('text_rank') + F('resonance_score') + F('total_quality'),
                    output_field=FloatField()
                )
            ).filter(
                # Return if they match the AI-expanded text OR their name resonated
                Q(text_rank__gt=0.01) | Q(resonance_score__gt=0.0)
            ).order_by('-absolute_score', '-date_joined')

        else:
            results = scored_users.order_by('-total_quality', '-date_joined')
    else:
        results = scored_users.order_by('-total_quality', '-date_joined')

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

    unread_count = 0
    if request.user.is_authenticated:
        try:
            from workspace.models import ChatMessage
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
# ==============================================================================
# 📡 2. LIVE SIGNALS (THE GLOBAL POSTS FEED)
# ==============================================================================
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


# ==============================================================================
# 🛠️ 3. NETWORK POST MANAGEMENT (CRUD)
# ==============================================================================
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


class NetworkPostCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Create a new post to broadcast to the network."""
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


class NetworkPostUpdateView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    """Edit an existing post."""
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


class NetworkPostDeleteView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    """Permanently delete a network post."""
    model = NetworkPost
    template_name = 'network/signal_confirm_delete.html'
    success_url = reverse_lazy('nexus_feed')
    success_message = "Initiative permanently removed."

    def test_func(self):
        """Security: Only the author can delete their post."""
        return self.request.user == self.get_object().author