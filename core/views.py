from django.shortcuts import render
# core/views.py
from django.shortcuts import render, get_object_or_404

def index_view(request):
    """
    The Landing Page.
    Renders the static HTML entry point.
    """
    return render(request, 'index.html')


