from .models import CompanyMember

def company_access_context(request):
    """
    Infects every template with 'managed_companies' if the user
    has Admin/Owner rights anywhere.
    """
    if request.user.is_authenticated:
        # Get all companies where Abebe is an Owner or Admin
        managed_memberships = CompanyMember.objects.filter(
            user=request.user,
            is_active=True,
            role__in=['OWNER', 'ADMIN']
        ).select_related('company')

        return {
            'user_managed_companies': [m.company for m in managed_memberships],
            'has_company_access': managed_memberships.exists()
        }
    return {'user_managed_companies': [], 'has_company_access': False}