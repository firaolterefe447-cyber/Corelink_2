from django.shortcuts import render

def index_view(request):
    """
    The Landing Page.
    Renders the static HTML entry point.
    """
    return render(request, 'index.html')


