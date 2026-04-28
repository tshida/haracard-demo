from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Q
from django.conf import settings
from .models import Card, CardLink, Scholar
from .forms import CardEditForm, PrimaryRefFormSet, SecondaryRefFormSet, CardLinkForm


def _guest_edit_allowed(user):
    """ゲストユーザーの編集可否を返す。settings.GUEST_EDIT_ENABLED で制御。"""
    if user.username == getattr(settings, 'GUEST_USERNAME', 'guest'):
        return getattr(settings, 'GUEST_EDIT_ENABLED', False)
    return True


def card_list(request):
    cards = Card.objects.select_related('scholar').prefetch_related('keywords')
    if not request.user.is_authenticated:
        cards = cards.filter(is_public=True)

    q = request.GET.get('q', '').strip()
    scholar_slug = request.GET.get('scholar', '')
    language = request.GET.get('lang', '')
    card_type = request.GET.get('type', '')
    author = request.GET.get('author', '').strip()

    if q:
        cards = cards.filter(
            Q(headword__icontains=q) |
            Q(headword_hk__icontains=q) |
            Q(transcription__icontains=q) |
            Q(keywords__name__icontains=q)
        ).distinct()
    if scholar_slug:
        cards = cards.filter(scholar__slug=scholar_slug)
    if language:
        cards = cards.filter(language=language)
    if card_type:
        cards = cards.filter(card_type=card_type)
    if author:
        cards = cards.filter(secondary_refs__author__icontains=author).distinct()

    scholars = Scholar.objects.all()
    return render(request, 'cards/card_list.html', {
        'cards': cards,
        'scholars': scholars,
        'q': q,
        'scholar_slug': scholar_slug,
        'language': language,
        'card_type': card_type,
        'author': author,
    })


def card_detail(request, card_id):
    card = get_object_or_404(Card, card_id=card_id)
    if not card.is_public and not request.user.is_authenticated:
        return redirect('cards:login')

    links_from = card.links_from.select_related('to_card__scholar', 'created_by')
    links_to = card.links_to.select_related('from_card__scholar', 'created_by')

    return render(request, 'cards/card_detail.html', {
        'card': card,
        'links_from': links_from,
        'links_to': links_to,
    })


@login_required
def card_edit(request, card_id):
    if not _guest_edit_allowed(request.user):
        return HttpResponseForbidden('ゲストユーザーの編集は現在無効です。')
    card = get_object_or_404(Card, card_id=card_id)
    if request.method == 'POST':
        form = CardEditForm(request.POST, request.FILES, instance=card)
        pref_formset = PrimaryRefFormSet(request.POST, instance=card, prefix='pref')
        sref_formset = SecondaryRefFormSet(request.POST, instance=card, prefix='sref')
        if form.is_valid() and pref_formset.is_valid() and sref_formset.is_valid():
            form.save()
            pref_formset.save()
            sref_formset.save()
            return redirect('cards:detail', card_id=card.card_id)
    else:
        form = CardEditForm(instance=card)
        pref_formset = PrimaryRefFormSet(instance=card, prefix='pref')
        sref_formset = SecondaryRefFormSet(instance=card, prefix='sref')

    return render(request, 'cards/card_edit.html', {
        'card': card,
        'form': form,
        'pref_formset': pref_formset,
        'sref_formset': sref_formset,
    })


@login_required
def card_history(request, card_id):
    card = get_object_or_404(Card, card_id=card_id)
    history = card.history.select_related('history_user').all()
    return render(request, 'cards/card_history.html', {
        'card': card,
        'history': history,
    })


@login_required
def add_link(request, card_id):
    if not _guest_edit_allowed(request.user):
        return HttpResponseForbidden('ゲストユーザーの編集は現在無効です。')
    card = get_object_or_404(Card, card_id=card_id)
    if request.method == 'POST':
        form = CardLinkForm(request.POST)
        if form.is_valid():
            link = form.save(commit=False)
            link.from_card = card
            link.created_by = request.user
            link.save()
            return redirect('cards:detail', card_id=card.card_id)
    else:
        form = CardLinkForm()
    return render(request, 'cards/add_link.html', {'card': card, 'form': form})


@login_required
def remove_link(request, link_id):
    link = get_object_or_404(CardLink, pk=link_id)
    card_id = link.from_card.card_id
    link.delete()
    return redirect('cards:detail', card_id=card_id)


def api_cards(request):
    cards = Card.objects.filter(is_public=True).prefetch_related(
        'primary_refs', 'secondary_refs', 'keywords', 'scholar'
    )
    data = []
    for c in cards:
        data.append({
            'id': c.card_id,
            'scholar': c.scholar.slug,
            'headword': c.headword,
            'headword_hk': c.headword_hk,
            'transcription': c.transcription,
            'language': c.language,
            'card_type': c.card_type,
            'keywords': [k.name for k in c.keywords.all()],
            'primary_refs': [
                {'work': r.work, 'vol': r.vol, 'chap': r.chap, 'verse': r.verse}
                for r in c.primary_refs.all()
            ],
            'secondary_refs': [
                {'author': r.author, 'year': r.year, 'title': r.title,
                 'journal': r.journal, 'vol': r.vol, 'pages': r.pages}
                for r in c.secondary_refs.all()
            ],
        })
    return JsonResponse(data, safe=False)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('cards:list')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(request.GET.get('next', '/'))
    else:
        form = AuthenticationForm()
    return render(request, 'cards/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('cards:list')
