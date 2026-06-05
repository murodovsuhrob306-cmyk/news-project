from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView, ListView
from hitcount.models import BlacklistIP, BlacklistUserAgent
from hitcount.utils import get_hitcount_model

from .models import News, Category
from .forms import ContactForm, CommentForm

def news_list(request):
    news_list = News.published.all()

    context = {
        "news_list": news_list
    }
    return render(request, "news/news_list.html", context)


def news_detail(request, id):
    news = get_object_or_404(News, id=id, status=News.Status.Published)

    #hitcount logic - to`g`ri usul
    hit_count = get_hitcount_model().objects.get_for_object(news)
    hits = hit_count.hits

    if request.session.session_key is None:
        request.session.create()

    #Oddiy usulda hit qoshish
    ip = request.META.get('REMOTE_ADDR', '')
    user_agent = request.META.get('HTTP_USER_AGENT', '')[:255]

    if not BlacklistIP.objects.filter(ip=ip).exists() and \
            not BlacklistUserAgent.objects.filter(user_agent=user_agent).exists():
        from hitcount.models import Hit
        hit_obj, created = Hit.objects.get_or_create(
            hitcount=hit_count,
            session=request.session.session_key,
            ip=ip,
        )
        if created:
            hits += 1
            hit_count.hits = hits
            hit_count.save()

    comments = news.comments.filter(active=True)
    new_comment = None
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect('login')
        comment_form = CommentForm(data= request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.news = news
            new_comment.user = request.user
            new_comment.save()
            comment_form = CommentForm()
    else:
        comment_form = CommentForm()
    context = {
        "news": news,
        "comments": comments,
        "new_comment": new_comment,
        "comment_form": comment_form
    }
    return render(request, 'news/news_detail.html', context)


def homePageView(request):
    categories = Category.objects.all()
    news_list = News.published.all().order_by('-publish_time')[:10]
    local_one = News.published.filter(category__name="Jamiyat").order_by("-publish_time")[:1]
    local_news = News.published.all().filter(category__name="Jamiyat").order_by("-publish_time")[1:5]

    context = {
        'news_list': news_list,
        "categories": categories,
        "local_one": local_one,
        "local_news": local_news,
    }
    return render(request, 'news/home_page.html', context)


class ContactPageView(TemplateView):
    template_name = 'news/contact.html'

    def get(self, request, *args, **kwargs):
        form = ContactForm()
        return render(request, 'news/contact.html', {'form': form})

    def post(self, request, *args, **kwargs):
        form = ContactForm(request.POST)

        if form.is_valid():
            form.save()
            return HttpResponse("<h2> Biz bilan bog`langaningiz uchun tashakkur! </h2>")

        return render(request, 'news/contact.html', {'form': form})

class SearchResultList(ListView):
    model = News
    template_name = 'news/search_results.html'
    context_object_name = 'barcha_yangiliklar'

    def get_queryset(self):
        query = self.request.GET.get('q')
        return News.objects.filter(
            Q(title__icontains=query) | Q(body__icontains=query)
        )






