from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Survey, Choice, Response
from .forms import SurveyForm

def home(request):
    query = request.GET.get('q', '')
    surveys = Survey.objects.filter(is_blocked=False)
    if query:
        surveys = surveys.filter(title__icontains=query)
    return render(request, 'home.html', {'surveys': surveys})


@login_required
def my_surveys(request):
    surveys = Survey.objects.filter(creator=request.user)
    now = timezone.now()
    return render(request, 'surveys/my_surveys.html', {'surveys': surveys, 'now': now})


@login_required
def participated_surveys(request):
    now = timezone.now()
    responses = Response.objects.filter(user=request.user).select_related('survey', 'choice')
    active = [r for r in responses if r.survey.deadline > now]
    finished = [r for r in responses if r.survey.deadline <= now]
    return render(request, 'surveys/participated.html', {'active': active, 'finished': finished})


@login_required
def survey_detail(request, pk):
    survey = get_object_or_404(Survey, pk=pk, is_blocked=False)
    now = timezone.now()
    already_answered = Response.objects.filter(survey=survey, user=request.user).exists()

    if request.method == 'POST' and not already_answered:
        choice_id = request.POST.get('choice')
        custom_text = request.POST.get('custom_text', '').strip()
        if choice_id:
            choice = get_object_or_404(Choice, pk=choice_id, survey=survey)
            Response.objects.create(survey=survey, user=request.user, choice=choice)
        elif custom_text and survey.allow_custom_answers:
            custom_choice = Choice.objects.create(survey=survey, text=custom_text, is_custom=True)
            Response.objects.create(survey=survey, user=request.user, choice=custom_choice)
        return redirect('survey_detail', pk=pk)

    show_results = (request.user == survey.creator) or (now >= survey.deadline and already_answered)

    results = []
    if show_results:
        total = Response.objects.filter(survey=survey).count()
        all_choices = Choice.objects.filter(survey=survey)
        for choice in all_choices:
            count = Response.objects.filter(survey=survey, choice=choice).count()
            if count > 0: 
                percent = round(count / total * 100) if total > 0 else 0
                results.append({
                    'choice': choice,
                    'count': count,
                    'percent': percent,
                })
        results.sort(key=lambda x: x['count'], reverse=True)

    return render(request, 'surveys/detail.html', {
        'survey': survey,
        'show_results': show_results,
        'already_answered': already_answered,
        'results': results,
        'now': now,
    })


@login_required
def create_survey(request):
    if request.method == 'POST':
        form = SurveyForm(request.POST)
        if form.is_valid():
            survey = form.save(commit=False)
            survey.creator = request.user
            survey.save()
            choices_raw = request.POST.getlist('choices')
            for text in choices_raw:
                if text.strip():
                    Choice.objects.create(survey=survey, text=text.strip())
            return redirect('my_surveys')
    else:
        form = SurveyForm()
    return render(request, 'surveys/create.html', {'form': form})

@login_required
def delete_survey(request, pk):
    survey = get_object_or_404(Survey, pk=pk)
    if request.user == survey.creator or request.user.is_staff:
        survey.delete()
    return redirect('my_surveys')