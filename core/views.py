import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Count, Q
from django.utils import timezone
from django.contrib import messages

from core.models import University, Opportunity, ScrapeLog
from core.scraper import scrape_university
from core.scheduler import get_scheduler_status


def home(request):
    universities    = University.objects.all()
    total_unis      = universities.count()
    total_opps      = Opportunity.objects.count()
    new_opps        = Opportunity.objects.filter(is_new=True).count()
    recent_opps     = Opportunity.objects.select_related('university')[:6]
    recent_logs     = ScrapeLog.objects.select_related('university')[:5]
    scheduler_info  = get_scheduler_status()

    category_counts = (
        Opportunity.objects
        .values('category')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    context = {
        'universities':     universities,
        'total_unis':       total_unis,
        'total_opps':       total_opps,
        'new_opps':         new_opps,
        'recent_opps':      recent_opps,
        'recent_logs':      recent_logs,
        'scheduler_info':   scheduler_info,
        'category_counts':  category_counts,
        'page_title':       'Dashboard',
    }
    return render(request, 'home.html', context)


def universities(request):
    uni_list = University.objects.annotate(opp_count=Count('opportunity'))

    context = {
        'universities': uni_list,
        'page_title':   'Universities',
    }
    return render(request, 'universities.html', context)


def opportunities(request):
    queryset = Opportunity.objects.select_related('university').all()

    search_query = request.GET.get('search', '').strip()
    if search_query:
        queryset = queryset.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    uni_filter = request.GET.get('university', '').strip()
    if uni_filter:
        queryset = queryset.filter(university__id=uni_filter)

    cat_filter = request.GET.get('category', '').strip()
    if cat_filter:
        queryset = queryset.filter(category=cat_filter)

    all_universities = University.objects.all()

    context = {
        'opportunities':    queryset,
        'all_universities': all_universities,
        'search_query':     search_query,
        'uni_filter':       uni_filter,
        'cat_filter':       cat_filter,
        'total_count':      queryset.count(),
        'categories':       ['internship', 'scholarship', 'fellowship', 'research', 'other'],
        'page_title':       'Opportunities',
    }
    return render(request, 'opportunities.html', context)


def analytics(request):
    per_university = (
        University.objects
        .annotate(opp_count=Count('opportunity'))
        .values('name', 'opp_count')
        .order_by('-opp_count')
    )

    per_category = (
        Opportunity.objects
        .values('category')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    from datetime import timedelta
    today = timezone.now().date()
    weekly_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = Opportunity.objects.filter(scraped_at__date=day).count()
        weekly_data.append({'date': str(day), 'count': count})

    chart_labels   = [d['date'] for d in weekly_data]
    chart_data     = [d['count'] for d in weekly_data]
    uni_labels     = [u['name'] for u in per_university]
    uni_data       = [u['opp_count'] for u in per_university]
    cat_labels     = [c['category'].capitalize() for c in per_category]
    cat_data       = [c['count'] for c in per_category]

    context = {
        'total_opps':       Opportunity.objects.count(),
        'new_opps':         Opportunity.objects.filter(is_new=True).count(),
        'total_unis':       University.objects.count(),
        'total_logs':       ScrapeLog.objects.count(),
        'per_university':   per_university,
        'per_category':     per_category,
        'chart_labels':     json.dumps(chart_labels),
        'chart_data':       json.dumps(chart_data),
        'uni_labels':       json.dumps(uni_labels),
        'uni_data':         json.dumps(uni_data),
        'cat_labels':       json.dumps(cat_labels),
        'cat_data':         json.dumps(cat_data),
        'page_title':       'Analytics',
    }
    return render(request, 'analytics.html', context)


def logs(request):
    log_list = ScrapeLog.objects.select_related('university').all()

    status_filter = request.GET.get('status', '').strip()
    if status_filter:
        log_list = log_list.filter(status=status_filter)

    uni_filter = request.GET.get('university', '').strip()
    if uni_filter:
        log_list = log_list.filter(university__id=uni_filter)

    context = {
        'logs':             log_list[:100],  # Show last 100 logs
        'all_universities': University.objects.all(),
        'status_filter':    status_filter,
        'uni_filter':       uni_filter,
        'page_title':       'Scrape Logs',
    }
    return render(request, 'logs.html', context)


def check_now(request, university_id):
    uni = get_object_or_404(University, pk=university_id)
    result = scrape_university(university_id)

    if result['status'] == 'success':
        messages.success(
            request,
            f"✅ {uni.name}: {result['new_count']} new opportunities found."
        )
    elif result['status'] == 'no_change':
        messages.info(
            request,
            f"ℹ️ {uni.name}: No changes detected."
        )
    else:
        messages.error(
            request,
            f"❌ {uni.name}: Scraping failed — {result['message']}"
        )

    return redirect('universities')


def check_all_now(request):
    from core.scraper import scrape_all_universities
    results = scrape_all_universities()

    total_new = sum(r.get('new_count', 0) for r in results)
    messages.success(
        request,
        f"✅ Scraping complete. {total_new} new opportunities found across all universities."
    )
    return redirect('home')


def api_opportunities(request):
    queryset = Opportunity.objects.select_related('university').all()

    search = request.GET.get('search', '').strip()
    uni_id = request.GET.get('university', '').strip()
    cat    = request.GET.get('category', '').strip()

    if search:
        queryset = queryset.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )
    if uni_id:
        queryset = queryset.filter(university__id=uni_id)
    if cat:
        queryset = queryset.filter(category=cat)

    data = []
    for opp in queryset[:50]:
        data.append({
            'id':           opp.id,
            'title':        opp.title,
            'description':  opp.description[:200],
            'link':         opp.link,
            'university':   opp.university.name,
            'category':     opp.category,
            'is_new':       opp.is_new,
            'scraped_at':   opp.scraped_at.strftime('%Y-%m-%d %H:%M'),
        })

    return JsonResponse({'count': len(data), 'opportunities': data})


@require_POST
def mark_seen(request, opportunity_id):
    opp = get_object_or_404(Opportunity, pk=opportunity_id)
    opp.is_new = False
    opp.save(update_fields=['is_new'])
    return JsonResponse({'status': 'ok'})
