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
# ==============================================================================
# IMPORTS REQUIRED FOR THE MAGIC (Put these at the top of your views.py)
# ==============================================================================
# ==============================================================================
# 🌌 THE SUPREME ORACLE ENGINE: DJANGO NATIVE (NO EXTENSIONS NEEDED)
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

# Standard Postgres Full-Text Search (No pg_trgm needed)
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from django.contrib.postgres.aggregates import StringAgg

CustomUser = get_user_model()


# ==============================================================================
# 🧠 PART 1: THE MASSIVE KNOWLEDGE GRAPH & SEMANTIC BRAIN
# ==============================================================================
class SupremeOracleEngine:
    """
    A futuristic, multi-pass Natural Language Processing Engine.
    Pass 1: Prefix Expansion ("py" -> "python")
    Pass 2: Fuzzy Phonetic Typo Correction ("Markkketir" -> "marketing")
    Pass 3: Deep Semantic Graph Traversal (Marketing -> SEO, Social Media, Branding)
    Pass 4: Constraint & Intent Extraction (Years of experience, hiring status)
    """

    STOP_WORDS = {
        'i', 'need', 'want', 'looking', 'for', 'a', 'an', 'the', 'who', 'knows',
        'can', 'someone', 'help', 'me', 'with', 'and', 'or', 'in', 'to', 'is', 'are'
    }

    # 🚀 1. THE PREFIX & SHORTCODE ENGINE (The "py" -> "python" solver)
    PREFIX_MAP = {
        'py': 'python', 'pyt': 'python', 'pyth': 'python',
        'js': 'javascript', 'ts': 'typescript',
        'ml': 'machine learning', 'ai': 'artificial intelligence', 'dl': 'deep learning',
        'dj': 'django', 'nd': 'node', 'rn': 'react native',
        'ux': 'user experience', 'ui': 'user interface',
        'mkt': 'marketing', 'dev': 'developer', 'eng': 'engineer',
        'db': 'database', 'sql': 'postgresql', 'sec': 'cybersecurity'
    }

    # 🚀 2. THE MASSIVE SEMANTIC KNOWLEDGE GRAPH (The "Marketing" -> "SEO" solver)
    # This maps core industries to their related fields, skills, and tools.
    KNOWLEDGE_GRAPH = {
        'marketing': [
            'seo', 'sem', 'digital marketing', 'content strategy', 'branding',
            'social media', 'growth hacking', 'b2b', 'b2c', 'sales', 'market research',
            'copywriting', 'advertising', 'public relations', 'hubspot', 'mailchimp'
        ],
        'developer': [
            'software engineer', 'programmer', 'coder', 'backend', 'frontend',
            'fullstack', 'web development', 'mobile development', 'system architecture'
        ],
        'frontend': [
            'react', 'vue', 'angular', 'javascript', 'typescript', 'html', 'css',
            'tailwind', 'bootstrap', 'ui', 'ux', 'web design'
        ],
        'backend': [
            'python', 'django', 'node', 'express', 'java', 'spring', 'go', 'golang',
            'ruby', 'rails', 'php', 'laravel', 'c#', '.net', 'api', 'microservices'
        ],
        'mobile': [
            'flutter', 'react native', 'ios', 'android', 'swift', 'kotlin', 'dart'
        ],
        'ai': [
            'machine learning', 'data science', 'deep learning', 'nlp', 'llm',
            'neural networks', 'tensorflow', 'pytorch', 'pandas', 'openai'
        ],
        'data': [
            'data analysis', 'data engineering', 'big data', 'sql', 'postgresql',
            'mysql', 'mongodb', 'powerbi', 'tableau', 'statistics'
        ],
        'design': [
            'ui/ux', 'graphic design', 'product design', 'figma', 'adobe xd',
            'photoshop', 'illustrator', 'creative direction', 'branding'
        ],
        'finance': [
            'accounting', 'fintech', 'investment', 'capital', 'crypto', 'blockchain',
            'financial modeling', 'auditing', 'banking', 'telebirr', 'chapa'
        ],
        'startup': [
            'founder', 'entrepreneur', 'ceo', 'cto', 'business development',
            'venture capital', 'pitching', 'product management', 'incubator'
        ]
    }

    # Flatten the knowledge graph keys and prefix values to create a massive dictionary
    # for our Fuzzy Typo Engine to compare against (fixes "Markkketir")
    GLOBAL_VOCABULARY = list(KNOWLEDGE_GRAPH.keys()) + [
        item for sublist in KNOWLEDGE_GRAPH.values() for item in sublist
    ] + ['django', 'developer', 'engineer', 'addis ababa', 'ethiopia']

    @classmethod
    @lru_cache(maxsize=8192)  # ⚡ RAM CACHE: Processes a search query ONCE, then returns instantly
    def analyze_intent(cls, raw_query):
        """Passes the raw text through the 4-stage Futuristic NLP Pipeline."""
        query = raw_query.lower().strip()

        # --- STAGE 1: BEHAVIORAL & HR EXTRACTION ---
        exp_match = re.search(r'(\d+)\+?\s*(years|yrs|yr)', query)
        min_experience = int(exp_match.group(1)) if exp_match else None
        is_hiring = any(word in query for word in ['hire', 'hiring', 'job', 'freelance'])
        is_senior = any(word in query for word in ['senior', 'lead', 'expert', 'director'])
        is_junior = any(word in query for word in ['junior', 'intern', 'fresher', 'student'])

        exact_phrases = re.findall(r'"([^"]*)"', query)
        locations = re.findall(r'location:([^\s]+)', query)
        skills = re.findall(r'skill:([^\s]+)', query)

        # Remove extracted metadata so we can process pure words
        cleaned = re.sub(r'"([^"]*)"|location:[^\s]+|skill:[^\s]+|\d+\+?\s*(years|yrs|yr)|[^\w\s]', '', query)

        # We separate direct matches from related matches so the Database can rank them differently!
        direct_keywords = set(exact_phrases)
        related_keywords = set()
        search_locations = set(locations)

        # Catch specific Ethiopian slang
        if 'sheger' in cleaned or 'finfinne' in cleaned or 'addis' in cleaned:
            search_locations.update(['addis ababa', 'addis', 'aa'])

        # --- STAGE 2: THE WORD-BY-WORD QUANTUM PARSER ---
        words = cleaned.split()
        for word in words:
            if word in cls.STOP_WORDS:
                continue

            # A. Prefix Expansion (e.g. "py" -> "python")
            if word in cls.PREFIX_MAP:
                actual_word = cls.PREFIX_MAP[word]
                direct_keywords.add(actual_word)
                word = actual_word  # Update word for semantic expansion

            # B. Fuzzy Typo Correction (e.g. "Markkketir" -> "marketing")
            # If word is >= 4 letters, allow typo correction against the massive vocabulary
            elif len(word) >= 4:
                close_matches = difflib.get_close_matches(word, cls.GLOBAL_VOCABULARY, n=1, cutoff=0.70)
                if close_matches:
                    word = close_matches[0]

            # C. Add the processed word as a direct keyword requirement
            if len(word) > 1:
                direct_keywords.add(word)

            # --- STAGE 3: DEEP SEMANTIC TRAVERSAL ---
            # If the user typed "marketing" (or misspelled it and we fixed it),
            # we pull all related fields (seo, branding, etc.) and put them in the RELATED bucket.
            for core_concept, related_fields in cls.KNOWLEDGE_GRAPH.items():
                if word == core_concept or word in related_fields:
                    related_keywords.add(core_concept)
                    related_keywords.update(related_fields)

        # Return two separate text strings:
        # 1. direct_query (High Priority: exactly what they asked for, typo-fixed)
        # 2. semantic_query (Medium Priority: related fields from the knowledge graph)
        return (
            " ".join(direct_keywords),
            " ".join(related_keywords - direct_keywords),  # Exclude direct from related
            list(search_locations),
            skills,
            min_experience,
            is_hiring,
            is_senior,
            is_junior
        )


# ==============================================================================
# 🌍 PART 2: THE GIANT FUTURISTIC DATABASE ENGINE
# ==============================================================================
def nexus_feed(request):
    raw_query = request.GET.get('q', '')
    role_filter = request.GET.get('role', 'ALL')

    # 🛡️ 1. THE BASE POOL
    base_users = CustomUser.objects.filter(
        is_active=True, is_public=True
    ).exclude(
        role__in=['ADMIN', 'FOUNDER']
    ).select_related(
        'visionary_profile', 'expert_profile', 'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # 💎 2. TEMPORAL GRAVITY & QUALITY MATH (The Base Ranking)
    scored_users = base_users.annotate(
        score_avatar=Case(When(avatar='', then=0), default=20, output_field=FloatField()),
        score_verified=Case(When(is_verified=True, then=15), default=0, output_field=FloatField()),

        # Temporal Gravity: Profiles active recently get up to +15 boost. Decays by 0.5 per day inactive.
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
        # 🧠 3. AWAKEN THE SUPREME ORACLE
        (
            direct_string,
            semantic_string,
            loc_tags, skill_tags,
            min_experience, is_hiring, is_senior, is_junior
        ) = SupremeOracleEngine.analyze_intent(raw_query)

        # --- APPLY INVISIBLE HR CONSTRAINTS ---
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

        # Temporal Experience Mathematics
        if min_experience:
            scored_users = scored_users.filter(expert_profile__years_experience__gte=min_experience)
        elif is_senior:
            scored_users = scored_users.filter(expert_profile__years_experience__gte=3)
        elif is_junior:
            scored_users = scored_users.filter(Q(expert_profile__years_experience__lte=2) | Q(role='VISIONARY'))

        # Availability Enforcement
        if is_hiring:
            scored_users = scored_users.filter(
                Q(expert_profile__collaboration_status='OPEN') |
                Q(visionary_profile__collaboration_status='OPEN')
            )

        # 🚀 4. THE CARTESIAN COMPRESSION & DUAL-VECTOR SCORING
        if direct_string or semantic_string:
            # Flatten database relations to prevent Cartesian Explosion (The Speed Shield)
            scored_users = scored_users.annotate(
                all_skills=StringAgg('expert_profile__skills__name', delimiter=' ', distinct=True),
                all_job_titles=StringAgg('company_memberships__job_title', delimiter=' ', distinct=True),
                all_company_sectors=StringAgg('company_memberships__company__sector', delimiter=' ', distinct=True),
                all_headlines=StringAgg('expert_profile__headlines__title', delimiter=' ', distinct=True),
                all_exp_roles=StringAgg('expert_profile__experiences__role_title', delimiter=' ', distinct=True)
            )

            # Define the Search Vector (Where we are looking)
            # A-Weight: Core Identity. B-Weight: Experience. C-Weight: Biographies.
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

            # ⚡ DUAL-QUERY CREATION ⚡
            # 1. Direct Query: Exactly what they asked for (e.g. "Marketing")
            direct_db_query = SearchQuery(direct_string, search_type='websearch') if direct_string else None
            # 2. Semantic Query: The related fields (e.g. "SEO Branding Sales")
            semantic_db_query = SearchQuery(semantic_string, search_type='websearch') if semantic_string else None

            # Base raw text string for regex fallback
            clean_query_word = direct_string.split()[0].lower() if direct_string else raw_query.split()[0].lower()

            # The Master Ranking Algorithm
            results = scored_users.annotate(

                # SCORE 1: DIRECT RANK (Multiplier: x100)
                # If they match exactly what was searched, massive points.
                direct_rank=Cast(SearchRank(search_vector, direct_db_query) * 100,
                                 FloatField()) if direct_db_query else Value(0.0, output_field=FloatField()),

                # SCORE 2: SEMANTIC RANK (Multiplier: x25)
                # If they match a related field (SEO instead of Marketing), good points, but less than direct.
                semantic_rank=Cast(SearchRank(search_vector, semantic_db_query) * 25,
                                   FloatField()) if semantic_db_query else Value(0.0, output_field=FloatField()),

                # SCORE 3: NAME RESONANCE (Fallback for typos on human names, no extensions needed)
                name_resonance=Case(
                    When(full_name__iregex=fr'\b{clean_query_word}\b', then=Value(50.0)),
                    When(full_name__icontains=clean_query_word, then=Value(15.0)),
                    default=Value(0.0),
                    output_field=FloatField()
                )

            ).annotate(
                # THE FINAL ALGORITHM: Text Relevance + Semantic Relevance + Name Match + Quality Gravity
                absolute_score=ExpressionWrapper(
                    F('direct_rank') + F('semantic_rank') + F('name_resonance') + F('total_quality'),
                    output_field=FloatField()
                )
            ).filter(
                # Display them if they matched ANYTHING (Direct, Semantic, or Name)
                Q(direct_rank__gt=0.01) | Q(semantic_rank__gt=0.01) | Q(name_resonance__gt=0.0)
            ).order_by('-absolute_score', '-date_joined')

        else:
            results = scored_users.order_by('-total_quality', '-date_joined')
    else:
        results = scored_users.order_by('-total_quality', '-date_joined')

    # 🧹 5. CLEANUP & HIGH-SPEED PAGINATION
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

    # 📬 INBOX BADGE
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