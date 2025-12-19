from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.conf import settings
from django.utils import timezone
from .models import Genre, Book, Listing, Community, CommunityMember, CommunityMessage, Exchange, User, DirectThread, DirectMessage
from .forms import ProfileForm, BookForm, ListingForm, CommunityForm, MessageForm, ExchangeRequestForm, DirectMessageForm
from .constants import KZ_CITIES
from .models import FAQEntry, AIQA
from .utils.text import normalize_question
from .services.ai import ask_openai
from django.utils.translation import gettext_lazy as _

AI_USERNAME = "john_henderson"

def home(request):
    listings = Listing.objects.select_related("book", "genre", "owner").order_by("-created_at")[:12]
    communities = Community.objects.order_by("-created_at")[:8]
    return render(request, "core/home.html", {"listings": listings, "communities": communities})

def search(request):
    q = (request.GET.get("q") or "").strip()
    listings = Listing.objects.none()
    communities = Community.objects.none()

    if q:
        listings = Listing.objects.select_related("book", "genre", "owner").filter(
            Q(book__title__icontains=q) |
            Q(book__author__icontains=q) |
            Q(city__icontains=q) |
            Q(genre__name__icontains=q) |
            Q(text__icontains=q)
        ).order_by("-created_at")

        communities = Community.objects.filter(
            Q(name__icontains=q) | Q(description__icontains=q)
        ).order_by("-created_at")

    return render(request, "core/search.html", {"q": q, "listings": listings, "communities": communities})

@login_required
def profile(request):
    my_listings = Listing.objects.select_related("book", "genre").filter(owner=request.user).order_by("-created_at")
    memberships = CommunityMember.objects.select_related("community").filter(user=request.user).order_by("-joined_at")
    inbox = Exchange.objects.select_related("listing", "from_user", "to_user", "listing__book").filter(
        to_user=request.user
    ).order_by("-created_at")
    outbox = Exchange.objects.select_related("listing", "from_user", "to_user", "listing__book").filter(
        from_user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "core/profile.html",
        {
            "my_listings": my_listings,
            "memberships": memberships,
            "inbox": inbox,
            "outbox": outbox,
        },
    )

@login_required
def complete_profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("profile")
    return render(request, "core/complete_profile.html", {"form": form})

def listing_list(request):
    listings = Listing.objects.select_related("book", "genre", "owner").order_by("-created_at")
    return render(request, "core/listing_list.html", {"listings": listings})


def user_list(request):
    city = (request.GET.get("city") or "").strip()
    users = User.objects.all().order_by("username")
    if city:
        users = users.filter(city=city)
    users = users.exclude(username="")

    city_choices = [("", _("Любой город"))] + [(c, c) for c in KZ_CITIES]
    return render(
        request,
        "core/user_list.html",
        {"users": users, "city": city, "city_choices": city_choices},
    )

@login_required
def listing_create(request):
    form = ListingForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        listing = form.save(owner=request.user)
        return redirect("listing_detail", pk=listing.pk)

    return render(request, "core/listing_create.html", {"form": form})

def listing_detail(request, pk: int):
    listing = get_object_or_404(Listing.objects.select_related("book", "genre", "owner"), pk=pk)
    can_request = request.user.is_authenticated and request.user != listing.owner
    return render(request, "core/listing_detail.html", {"listing": listing, "can_request": can_request})

@login_required
@login_required
def exchange_request(request, pk: int):
    listing = get_object_or_404(Listing, pk=pk)
    if listing.owner == request.user:
        return redirect("listing_detail", pk=pk)

    form = ExchangeRequestForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        Exchange.objects.create(
            listing=listing,
            from_user=request.user,
            to_user=listing.owner,
            offered_book=form.cleaned_data.get("offered_book"),
            status="pending",
        )
        return redirect("exchange_inbox")

    return render(request, "core/exchange_request.html", {"listing": listing, "form": form})

@login_required
def exchange_inbox(request):
    incoming = Exchange.objects.select_related("listing__book", "from_user", "offered_book").filter(to_user=request.user).order_by("-created_at")
    outgoing = Exchange.objects.select_related("listing__book", "to_user", "offered_book").filter(from_user=request.user).order_by("-created_at")
    return render(request, "core/exchanges.html", {"incoming": incoming, "outgoing": outgoing})

@login_required
def exchange_update(request, exchange_id: int, status: str):
    ex = get_object_or_404(Exchange, pk=exchange_id)
    if ex.to_user != request.user:
        return redirect("exchange_inbox")
    if status not in {"confirmed","cancelled","completed"}:
        return redirect("exchange_inbox")
    ex.status = status
    if status == "completed":
        ex.completed_at = timezone.now()
        ex.listing.status = "exchanged"
        ex.listing.save(update_fields=["status"])
    ex.save()
    return redirect("exchange_inbox")


@login_required
@login_required
def chat_list(request):
    memberships = CommunityMember.objects.select_related("community").filter(user=request.user).order_by("-joined_at")
    threads = (
        DirectThread.objects
        .filter(participants=request.user)
        .prefetch_related("participants")
        .order_by("-created_at")
    )

    thread_items = []
    for t in threads:
        thread_items.append({
            "thread": t,
            "other": t.other_user(request.user),
        })

    return render(request, "core/chat_list.html", {
        "memberships": memberships,
        "thread_items": thread_items,
    })

def community_list(request):
    communities = Community.objects.order_by("-created_at")
    return render(request, "core/community_list.html", {"communities": communities})

@login_required
def community_create(request):
    form = CommunityForm(request.POST or None, request.FILES or None, initial={"genre": request.GET.get("genre")})
    if request.method == "POST" and form.is_valid():
        c = form.save(commit=False)
        c.creator = request.user
        c.rules_text = settings.DEFAULT_COMMUNITY_RULES
        c.save()
        CommunityMember.objects.get_or_create(community=c, user=request.user, defaults={"role":"admin"})

        john = User.objects.filter(username="john_henderson").first()
        if john:
            CommunityMember.objects.get_or_create(community=c, user=john, defaults={"role":"moderator"})

        CommunityMessage.objects.create(
            community=c, author=john or request.user, from_ai=True,
            text="Правила сообщества:\n" + c.rules_text
        )
        return redirect("community_detail", pk=c.pk)
    return render(request, "core/community_create.html", {"form": form})

def community_detail(request, pk: int):
    c = get_object_or_404(Community, pk=pk)
    is_member = False
    if request.user.is_authenticated:
        is_member = CommunityMember.objects.filter(community=c, user=request.user).exists()
    return render(request, "core/community_detail.html", {"community": c, "is_member": is_member})

@login_required
def community_join(request, pk: int):
    c = get_object_or_404(Community, pk=pk)
    CommunityMember.objects.get_or_create(community=c, user=request.user, defaults={"role":"member"})

    john = User.objects.filter(username="john_henderson").first()
    CommunityMessage.objects.create(
        community=c, author=john or request.user, from_ai=True,
        text=f"Добро пожаловать, {request.user.username}!\nПравила сообщества:\n{c.rules_text or settings.DEFAULT_COMMUNITY_RULES}"
    )
    return redirect("community_chat", pk=pk)

@login_required
def community_chat(request, pk: int):
    c = get_object_or_404(Community, pk=pk)
    if not CommunityMember.objects.filter(community=c, user=request.user).exists():
        return redirect("community_detail", pk=pk)

    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        msg = form.save(commit=False)
        msg.community = c
        msg.author = request.user
        msg.save()
        return redirect("community_chat", pk=pk)

    chat_messages = c.messages.select_related("author").order_by("created_at")[:200]
    return render(request, "core/community_chat.html", {
        "community": c,
        "form": form,
        "chat_messages": chat_messages,
    })

@login_required
def direct_list(request):
    threads = (
        DirectThread.objects
        .filter(participants=request.user)
        .prefetch_related("participants")
        .order_by("-created_at")
    )

    thread_items = []
    for t in threads:
        other = t.other_user(request.user)   
        if other:
            thread_items.append({"thread": t, "other": other})

    return render(request, "core/direct_list.html", {"thread_items": thread_items})


@login_required
def direct_start(request, user_id: int):
    other = get_object_or_404(User, pk=user_id)
    if other.pk == request.user.pk:
        return redirect("direct_list")

    existing = (
        DirectThread.objects.filter(participants=request.user)
        .filter(participants=other)
        .distinct()
        .first()
    )
    if existing:
        return redirect("direct_chat", pk=existing.pk)

    thread = DirectThread.objects.create()
    thread.participants.add(request.user, other)
    return redirect("direct_chat", pk=thread.pk) 

@login_required
def direct_chat(request, pk):
    thread = get_object_or_404(DirectThread, pk=pk)

    if not thread.participants.filter(pk=request.user.pk).exists():
        return redirect("direct_list")

    other = thread.other_user(request.user)

    if request.method == "POST":
        form = DirectMessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.thread = thread
            msg.author = request.user
            msg.from_ai = False
            msg.save()

            # ИИ включаем ТОЛЬКО если собеседник john_henderson
            if other and other.username == AI_USERNAME:
                q_text = (msg.text or "").strip()
                if q_text:
                    q_key = normalize_question(q_text)

                    # 1) мгновенный ответ из готового FAQ
                    faq = FAQEntry.objects.filter(is_active=True, question_key=q_key).first()
                    if faq:
                        answer_text = faq.answer
                    else:
                        # 2) кэш: уже спрашивали — достаем сразу
                        cached = (
                            AIQA.objects
                            .filter(thread_id=thread.pk, question_key=q_key)
                            .order_by("-created_at")
                            .first()
                        )
                        if cached:
                            answer_text = cached.answer
                        else:
                            # 3) иначе зовём OpenAI и сохраняем
                            answer_text = ask_openai(q_text)
                            AIQA.objects.create(
                                question=q_text,
                                answer=answer_text,
                                question_key=q_key,
                                thread_id=thread.pk,
                                asked_by=request.user,
                            )

                    # сохраняем авто-ответ как сообщение от john_henderson
                    DirectMessage.objects.create(
                        thread=thread,
                        author=other,   # автор = john_henderson
                        text=answer_text,
                        from_ai=True,
                    )

            return redirect("direct_chat", pk=thread.pk)
    else:
        form = DirectMessageForm()

    chat_messages = thread.messages.select_related("author").order_by("created_at")[:400]
    return render(request, "core/direct_chat.html", {
        "thread": thread,
        "other": other,
        "form": form,
        "chat_messages": chat_messages,
    })

def genre_select(request):
    genres = Genre.objects.order_by("name")
    next_url = request.GET.get("next") or "community_create"
    return render(request, "core/genre_select.html", {"genres": genres, "next_url": next_url})

