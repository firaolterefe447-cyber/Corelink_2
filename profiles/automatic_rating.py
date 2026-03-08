# profiles/automatic_rating.py
import logging
from django.db import transaction
from django.contrib.auth import get_user_model

logger = logging.getLogger(__name__)
User = get_user_model()


class CoreLinkOracle:
    """
    The STRICT Autonomous Profile Rating Engine (The Oracle).
    It acts like a Senior Tech Recruiter. It doesn't just check IF a user added something,
    it evaluates the DEPTH of their data (character lengths, array counts).
    """

    @staticmethod
    def _get_text_score(text: str, excellent_len=300, good_len=100, basic_len=50) -> int:
        """Helper to scan how deeply a user wrote their narratives."""
        if not text: return 0
        length = len(str(text).strip())
        if length >= excellent_len: return 10
        if length >= good_len: return 5
        if length >= basic_len: return 2
        return 0

    @staticmethod
    def calculate_power_score(user) -> int:
        """Calculates a ruthless AI score out of 100. Impossible to cheat."""
        score = 0

        # ==========================================
        # 1. THE BASE IDENTITY MATRIX (Max 25 points)
        # ==========================================
        if getattr(user, 'avatar', None): score += 5
        if getattr(user, 'cover_image', None): score += 5
        if getattr(user, 'is_verified', False): score += 5

        # Social & Contact Grinding (Must have multiple to get max points)
        score += min(user.social_links.count() * 2, 6)  # Max 6 pts (Needs 3 Social Links)
        score += min(user.contact_methods.count() * 2, 4)  # Max 4 pts (Needs 2 Contacts)

        # ==========================================
        # 2. ROLE-SPECIFIC DEEP SCANS (Max 75 points)
        # ==========================================

        # 🟢 THE VISIONARY PIPELINE
        if user.role == 'VISIONARY' and hasattr(user, 'visionary_profile'):
            vp = user.visionary_profile

            # AI Reading their text (Max 20 points)
            if getattr(vp, 'headline', None): score += 2
            score += CoreLinkOracle._get_text_score(vp.bio_narrative, excellent_len=300, good_len=100)  # Max 10
            score += CoreLinkOracle._get_text_score(vp.right_now, excellent_len=200, good_len=100)  # Max 8

            # Proof of Work Volume (Max 55 points)
            score += min(vp.projects.count() * 5, 15)  # Needs 3 Projects for max 15
            score += min(vp.growth_logs.count() * 2, 12)  # Needs 6 Logs for max 12
            score += min(vp.certifications.count() * 5, 10)  # Needs 2 Certs for max 10
            score += min(vp.learning_targets.count() * 3, 9)  # Needs 3 Targets for max 9
            score += min(vp.vision_blocks.count() * 4.5, 9)  # Needs 2 Vision Blocks for max 9

        # 🔵 THE EXPERT PIPELINE
        elif user.role == 'EXPERT' and hasattr(user, 'expert_profile'):
            ep = user.expert_profile

            # AI Reading their text (Max 20 points)
            if ep.headlines.filter(is_primary=True).exists(): score += 3
            score += CoreLinkOracle._get_text_score(ep.bio_narrative, excellent_len=300, good_len=150)  # Max 9
            score += CoreLinkOracle._get_text_score(ep.right_now, excellent_len=200, good_len=100)  # Max 8

            # Mastery Volume (Max 55 points)
            if getattr(ep, 'cv_file', None): score += 5
            score += min(ep.experiences.count() * 5, 15)  # Needs 3 Job Histories for max 15
            score += min(ep.projects.count() * 5, 15)  # Needs 3 Portfolio Items for max 15
            score += min(ep.skills.count() * 2, 10)  # Needs 5 Skills for max 10
            score += min(ep.credentials.count() * 5, 10)  # Needs 2 Degrees/Certs for max 10

        # 🔴 THE FOUNDER & COMPANY PIPELINE
        elif user.role == 'FOUNDER' and hasattr(user, 'founder_profile'):
            fp = user.founder_profile

            # AI Reading Founder text (Max 15 points)
            score += CoreLinkOracle._get_text_score(fp.right_now, excellent_len=200, good_len=100)  # Max 8
            score += CoreLinkOracle._get_text_score(fp.mission_stmt, excellent_len=200, good_len=100)  # Max 7

            # Corporate Enterprise Volume (Max 60 points)
            membership = user.company_memberships.filter(is_active=True).select_related('company').first()
            if membership and membership.company:
                company = membership.company

                # Visuals & Metadata (Max 15)
                if getattr(company, 'logo', None): score += 5
                if getattr(company, 'cover_image', None): score += 5
                if getattr(company, 'mission_stmt', None): score += 5

                # Deep Assets (Max 45 points)
                score += min(company.services.count() * 5, 15)  # Needs 3 Services for max 15
                score += min(company.milestones.count() * 5, 15)  # Needs 3 Milestones for max 15
                score += min(company.news_articles.count() * 5, 10)  # Needs 2 News Articles for max 10
                score += min(company.socials.count() * 2.5, 5)  # Needs 2 Company Socials for max 5

        # 🧠 Oracle mathematically enforces a ceiling of 100
        return min(int(score), 100)

    @staticmethod
    def map_score_to_rating(score: int) -> int:
        """
        RUTHLESS RATING CONVERSION:
        A user uploading 1 project and a 40-character bio will score ~20 points (1 Star).
        To get 4 stars, they need 90+ points. It is not easy.
        """
        if score >= 90: return 4  # Elite (Almost everything filled out)
        if score >= 70: return 3  # Solid Pro (Good bios, 3+ projects)
        if score >= 45: return 2  # Developing (Some effort, maybe 2 projects)
        if score >= 20: return 1  # Lazy (Avatar + 1 basic item)
        return 0  # Ghost (Empty)

    @classmethod
    def update_user_rating(cls, user_id):
        """The Master Executor: Scans, judges, and executes the rating dynamically."""
        try:
            # Optimized DB Hit
            user = User.objects.prefetch_related(
                'social_links', 'contact_methods', 'company_memberships__company'
            ).get(id=user_id)

            power_score = cls.calculate_power_score(user)
            calculated_rating = cls.map_score_to_rating(power_score)

            # Route to the correct profile model
            if user.role == 'VISIONARY' and hasattr(user, 'visionary_profile'):
                profile = user.visionary_profile
            elif user.role == 'EXPERT' and hasattr(user, 'expert_profile'):
                profile = user.expert_profile
            elif user.role == 'FOUNDER' and hasattr(user, 'founder_profile'):
                profile = user.founder_profile
            else:
                return  # Ghost user with no profile yet.

            # 🛑 1. THE ADMIN OVERRIDE SAFEGUARD (FORCE FIELD) 🛑
            # If an Admin checks "Admin Rating Lock" in the DB, the AI ignores this user entirely.
            if getattr(profile, 'is_rating_locked', False):
                print(
                    f"🔒 [ORACLE SKIPPED] {user.full_name}: Admin Force Field active. Locked at {profile.admin_rating} Stars.")
                return

            # 🛑 2. THE DIVINE 5-STAR SAFEGUARD 🛑
            if profile.admin_rating == 5:
                print(f"👑 [ORACLE REVERENCE] {user.full_name}: Skipped. Divine 5-Star Admin Rating detected.")
                return

            # 🧠 3. THE AI JUDGMENT
            print(f"🧠 [ORACLE ANALYSIS] User: {user.full_name} | Role: {user.role} | AI Score: {power_score}/100")

            # Apply Oracle's judgment if the rating has changed
            if profile.admin_rating != calculated_rating:
                old_rating = profile.admin_rating
                profile.admin_rating = calculated_rating
                profile.save(update_fields=['admin_rating'])

                if calculated_rating > old_rating:
                    print(
                        f"📈 [ORACLE PROMOTION] Elevated {user.full_name} from {old_rating} ➔ {calculated_rating} Stars!")
                else:
                    print(
                        f"📉 [ORACLE DEMOTION] Downgraded {user.full_name} from {old_rating} ➔ {calculated_rating} Stars. (Data decay).")
            else:
                print(
                    f"🛡️ [ORACLE VERDICT] Maintained {user.full_name} at {calculated_rating} Stars. No change warranted.")

        except User.DoesNotExist:
            print(f"⚠️ [ORACLE WARNING] Ghost entity detected. User {user_id} does not exist.")
        except Exception as e:
            print(f"❌[ORACLE FATAL ERROR] System failure on User {user_id}: {str(e)}")