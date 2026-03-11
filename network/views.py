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
# ==============================================================================
# 🌌 THE OMNI-INDUSTRY SUPREME ORACLE (100/10 ARCHITECTURE)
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

# Standard Postgres Full-Text Search (No pg_trgm needed, perfectly cPanel safe)
from django.contrib.postgres.search import SearchVector, SearchQuery, SearchRank
from django.contrib.postgres.aggregates import StringAgg

CustomUser = get_user_model()


# ==============================================================================
# 🧠 PART 1: THE MASSIVE CROSS-DISCIPLINARY KNOWLEDGE GRAPH
# ==============================================================================
class OmniIndustryOracle:
    """
    An Enterprise-Grade NLP Graph. Spans across ALL human professional sectors.
    Understands abbreviations, local slang, and deep semantic relationships.
    """

    STOP_WORDS = {
        'i', 'need', 'want', 'looking', 'for', 'a', 'an', 'the', 'who', 'knows',
        'can', 'someone', 'help', 'me', 'with', 'and', 'or', 'in', 'to', 'is', 'are'
    }

    # 🌍 Omni-Industry Abbreviations & Local Context Engine
    PREFIX_MAP = {
        # General & Medical
        'dr': 'doctor', 'rn': 'nurse', 'cpa': 'accountant', 'hr': 'human resources',
        'pr': 'public relations', 'ceo': 'executive', 'cto': 'executive',
        # Tech
        'py': 'python', 'js': 'javascript', 'ml': 'machine learning', 'ai': 'artificial intelligence',
        'ux': 'user experience', 'ui': 'user interface', 'dev': 'developer', 'eng': 'engineer',
        # Local Ethiopian Context
        'adis': 'addis', 'abeba': 'ababa', 'sheger': 'addis ababa', 'finfinne': 'addis ababa',
        'etopia': 'ethiopia', 'telebirr': 'fintech', 'chapa': 'fintech', 'cbe': 'banking'
    }

    # 🌌 THE MASSIVE OMNI-INDUSTRY SEMANTIC GRAPH
    # Maps user searches to a massive web of related fields and skills
    KNOWLEDGE_GRAPH = {
        # --- HEALTHCARE & MEDICINE ---
        'medical': ['doctor', 'nurse', 'surgeon', 'pharmacy', 'pharmacist', 'clinic', 'hospital', 'dentist',
                    'public health', 'therapy', 'pediatrics'],
        'healthcare': ['medical', 'hospital', 'clinic', 'wellness', 'psychology', 'therapist', 'caregiver',
                       'nutrition'],

        # --- LAW & GOVERNANCE ---
        'law': ['lawyer', 'attorney', 'legal', 'corporate law', 'advocate', 'court', 'litigation', 'paralegal', 'judge',
                'compliance'],
        'ngo': ['non-profit', 'humanitarian', 'united nations', 'usaid', 'development', 'grant writing', 'policy',
                'social work'],

        # --- AGRICULTURE & EXPORT (Crucial for Africa/Ethiopia) ---
        'agriculture': ['farming', 'agritech', 'agronomy', 'coffee export', 'livestock', 'horticulture', 'supply chain',
                        'sustainability', 'farmer'],
        'logistics': ['supply chain', 'import', 'export', 'freight', 'customs', 'warehouse', 'transportation',
                      'delivery', 'fleet management'],

        # --- ENGINEERING & CONSTRUCTION ---
        'engineering': ['civil engineering', 'mechanical', 'electrical', 'structural', 'cad', 'autocad', 'architect',
                        'infrastructure'],
        'construction': ['builder', 'contractor', 'architecture', 'project management', 'real estate', 'surveyor',
                         'masonry'],

        # --- BUSINESS, FINANCE & SALES ---
        'finance': ['accounting', 'auditing', 'banking', 'investment', 'capital', 'crypto', 'financial modeling', 'tax',
                    'cfo', 'fintech'],
        'marketing': ['seo', 'branding', 'digital marketing', 'social media', 'growth hacking', 'b2b', 'sales',
                      'advertising', 'public relations'],
        'business': ['entrepreneur', 'founder', 'management', 'executive', 'startup', 'strategy', 'operations', 'hr',
                     'human resources'],

        # --- CREATIVE, ARTS & MEDIA ---
        'creative': ['art', 'photography', 'filmmaking', 'writing', 'music', 'entertainment', 'video editing',
                     'animator', 'director'],
        'design': ['graphic design', 'ui/ux', 'product design', 'figma', 'photoshop', 'illustrator', 'branding',
                   'fashion'],
        'media': ['journalism', 'reporter', 'broadcasting', 'news', 'content creation', 'copywriting', 'author'],

        # --- EDUCATION & ACADEMIA ---
        'education': ['teacher', 'professor', 'tutor', 'curriculum', 'school', 'university', 'researcher', 'academia',
                      'e-learning'],

        # --- TECHNOLOGY & SOFTWARE ---
        'developer': ['software engineer', 'programmer', 'coder', 'backend', 'frontend', 'fullstack', 'web development',
                      'mobile app'],
        'frontend': ['react', 'vue', 'angular', 'javascript', 'html', 'css', 'tailwind', 'bootstrap'],
        'backend': ['python', 'django', 'node', 'java', 'go', 'ruby', 'api', 'database', 'sql', 'postgresql'],
        'ai': ['machine learning', 'data science', 'deep learning', 'nlp', 'llm', 'neural networks', 'data analysis']
    }

    # Flatten for the Fuzzy Typo Engine (allows us to correct typos across ALL industries)
    GLOBAL_VOCABULARY = list(KNOWLEDGE_GRAPH.keys()) + [
        item for sublist in KNOWLEDGE_GRAPH.values() for item in sublist
    ]

    @classmethod
    @lru_cache(maxsize=10000)  # ⚡ 0.000001s Memory Cache for entire platform searches
    def process_omni_intent(cls, raw_query):
        """The 4-Stage Mind-Reading Pipeline."""
        query = raw_query.lower().strip()

        # 🕵️‍♂️ STAGE 1: HR & CONSTRAINTS EXTRACTION
        exp_match = re.search(r'(\d+)\+?\s*(years|yrs|yr)', query)
        min_experience = int(exp_match.group(1)) if exp_match else None
        is_hiring = any(word in query for word in ['hire', 'hiring', 'job', 'freelance', 'contract'])
        is_senior = any(word in query for word in ['senior', 'lead', 'expert', 'director', 'head', 'chief'])
        is_junior = any(word in query for word in ['junior', 'intern', 'fresher', 'student', 'assistant'])

        exact_phrases = re.findall(r'"([^"]*)"', query)
        locations = re.findall(r'location:([^\s]+)', query)
        skills = re.findall(r'skill:([^\s]+)', query)

        cleaned = re.sub(r'"([^"]*)"|location:[^\s]+|skill:[^\s]+|\d+\+?\s*(years|yrs|yr)|[^\w\s]', '', query)

        direct_keywords = set(exact_phrases)
        semantic_keywords = set()
        search_locations = set(locations)

        # Local Context Resolver
        if any(w in cleaned for w in ['sheger', 'finfinne', 'addis']):
            search_locations.update(['addis ababa', 'addis', 'aa'])

        # 🧠 STAGE 2: OMNI-INDUSTRY WORD PROCESSING
        words = cleaned.split()
        for word in words:
            if word in cls.STOP_WORDS:
                continue

            # Prefix/Abbreviation Expansion (e.g., 'dr' -> 'doctor')
            if word in cls.PREFIX_MAP:
                word = cls.PREFIX_MAP[word]

            # Fuzzy Typo Engine (e.g., 'agriculure' -> 'agriculture')
            elif len(word) >= 4:
                close_matches = difflib.get_close_matches(word, cls.GLOBAL_VOCABULARY, n=1, cutoff=0.75)
                if close_matches:
                    word = close_matches[0]

            if len(word) > 1:
                direct_keywords.add(word)

            # 🌌 STAGE 3: THE SEMANTIC GRAPH TRAVERSAL
            # If they search "Lawyer", we silently add "Legal, Attorney, Court, Advocate" to semantic_keywords
            for core_concept, related_fields in cls.KNOWLEDGE_GRAPH.items():
                if word == core_concept or word in related_fields:
                    semantic_keywords.add(core_concept)
                    semantic_keywords.update(related_fields)

        return (
            " ".join(direct_keywords),
            " ".join(semantic_keywords - direct_keywords),  # Only keep related fields that weren't directly typed
            list(search_locations),
            skills,
            min_experience,
            is_hiring,
            is_senior,
            is_junior
        )


# ==============================================================================
# 🌍 PART 2: THE PLATINUM-PRIORITY SEARCH ENGINE
# ==============================================================================
def nexus_feed(request):
    raw_query = request.GET.get('q', '')
    role_filter = request.GET.get('role', 'ALL')

    # 🛡️ 1. BASE SHIELD
    base_users = CustomUser.objects.filter(
        is_active=True, is_public=True,is_nexus_visible=True
    ).exclude(
        role__in=['ADMIN', 'FOUNDER']
    ).select_related(
        'visionary_profile', 'expert_profile', 'founder_profile'
    ).prefetch_related(
        'company_memberships__company'
    )

    # 💎 2. TEMPORAL GRAVITY (Freshness & Admin Quality)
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
        # 🧠 3. AWAKEN THE OMNI-INDUSTRY ORACLE
        (
            direct_string,
            semantic_string,
            loc_tags, skill_tags,
            min_experience, is_hiring, is_senior, is_junior
        ) = OmniIndustryOracle.process_omni_intent(raw_query)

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

        if min_experience:
            scored_users = scored_users.filter(expert_profile__years_experience__gte=min_experience)
        elif is_senior:
            scored_users = scored_users.filter(expert_profile__years_experience__gte=5)
        elif is_junior:
            scored_users = scored_users.filter(Q(expert_profile__years_experience__lte=2) | Q(role='VISIONARY'))

        if is_hiring:
            scored_users = scored_users.filter(
                Q(expert_profile__collaboration_status='OPEN') |
                Q(visionary_profile__collaboration_status='OPEN')
            )

        # 🚀 4. THE CARTESIAN COMPRESSION & PLATINUM-PRIORITY VECTORS
        if direct_string or semantic_string:
            scored_users = scored_users.annotate(
                all_skills=StringAgg('expert_profile__skills__name', delimiter=' ', distinct=True),
                all_job_titles=StringAgg('company_memberships__job_title', delimiter=' ', distinct=True),
                all_company_sectors=StringAgg('company_memberships__company__sector', delimiter=' ', distinct=True),
                all_headlines=StringAgg('expert_profile__headlines__title', delimiter=' ', distinct=True),
                all_exp_roles=StringAgg('expert_profile__experiences__role_title', delimiter=' ', distinct=True)
            )

            # 👑 THE PLATINUM VECTOR (Titles, Fields of Interest, Headlines) - Highest Density Match
            platinum_vector = (
                    SearchVector('visionary_profile__headline', weight='A') +
                    SearchVector('visionary_profile__current_title', weight='A') +
                    SearchVector('visionary_profile__field_of_interest', weight='A') +
                    SearchVector('all_headlines', weight='A')
            )

            # 🥇 THE GOLD VECTOR (Skills, Roles, Sectors) - Medium Match
            gold_vector = (
                    SearchVector('all_skills', weight='A') +
                    SearchVector('all_job_titles', weight='B') +
                    SearchVector('all_company_sectors', weight='B') +
                    SearchVector('all_exp_roles', weight='B')
            )

            # 🥈 THE SILVER VECTOR (Biographies, Long Text) - Lowest Density Match
            silver_vector = (
                    SearchVector('visionary_profile__bio_narrative', weight='C') +
                    SearchVector('expert_profile__bio_narrative', weight='C')
            )

            direct_db_query = SearchQuery(direct_string, search_type='websearch') if direct_string else None
            semantic_db_query = SearchQuery(semantic_string, search_type='websearch') if semantic_string else None

            # Base word for Regex Fallback
            clean_query_word = direct_string.split()[0].lower() if direct_string else raw_query.split()[0].lower()

            results = scored_users.annotate(

                # 👑 PLATINUM SCORE (Multiplier x1000)
                # Forces people whose actual TITLE or FIELD OF INTEREST matches to the absolute top.
                platinum_rank=Cast(SearchRank(platinum_vector, direct_db_query) * 1000.0,
                                   FloatField()) if direct_db_query else Value(0.0, output_field=FloatField()),

                # 🥇 GOLD SCORE (Multiplier x300)
                # Skills and job history matter, but less than current Title/Field.
                gold_rank=Cast(SearchRank(gold_vector, direct_db_query) * 300.0,
                               FloatField()) if direct_db_query else Value(0.0, output_field=FloatField()),

                # 🥈 SILVER SCORE (Multiplier x50)
                # Mentioned it deep inside a biography.
                silver_rank=Cast(SearchRank(silver_vector, direct_db_query) * 50.0,
                                 FloatField()) if direct_db_query else Value(0.0, output_field=FloatField()),

                # 🌌 SEMANTIC NETWORK SCORE (Multiplier x100)
                # They didn't write "Marketing", but they wrote "SEO", "Sales", "Branding".
                semantic_rank=Cast(
                    SearchRank(platinum_vector, semantic_db_query) * 100.0 +
                    SearchRank(gold_vector, semantic_db_query) * 50.0,
                    FloatField()
                ) if semantic_db_query else Value(0.0, output_field=FloatField()),

                # 🎯 EXACT REGEX BOOST FOR TITLES & NAMES (The Ultimate Guarantee)
                # If SearchRank fails on edge cases, this mathematically guarantees exact matches get 500+ points.
                regex_boost=Case(
                    When(full_name__iregex=fr'\b{clean_query_word}\b', then=Value(1000.0)),
                    When(visionary_profile__field_of_interest__iregex=fr'\b{clean_query_word}\b', then=Value(800.0)),
                    When(visionary_profile__headline__iregex=fr'\b{clean_query_word}\b', then=Value(800.0)),
                    When(all_headlines__iregex=fr'\b{clean_query_word}\b', then=Value(800.0)),
                    default=Value(0.0),
                    output_field=FloatField()
                )

            ).annotate(
                # THE ABSOLUTE MASTER FORMULA
                absolute_score=ExpressionWrapper(
                    F('platinum_rank') +
                    F('gold_rank') +
                    F('silver_rank') +
                    F('semantic_rank') +
                    F('regex_boost') +
                    F('total_quality'),
                    output_field=FloatField()
                )
            ).filter(
                # Show them if they matched ANY of the Vectors, Semantic Graphs, or Regex Boosts
                Q(platinum_rank__gt=0.0) |
                Q(gold_rank__gt=0.0) |
                Q(silver_rank__gt=0.0) |
                Q(semantic_rank__gt=0.0) |
                Q(regex_boost__gt=0.0)
            ).order_by('-is_selected','-absolute_score', '-date_joined')

        else:
            results = scored_users.order_by('-is_selected','-total_quality', '-date_joined')
    else:
        results = scored_users.order_by('-is_selected','-total_quality', '-date_joined')

    # 🧹 5. CLEANUP & HIGH-SPEED PAGINATION
    if role_filter and role_filter != 'ALL':
        results = results.filter(role=role_filter)

    results = results.distinct()

    paginator = Paginator(results, 1000)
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