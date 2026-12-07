from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .forms import RegisterForm, LoginForm,ProfileForm, JobForm
from .models import Profile, Job, Application


def get_profile(user):
    return Profile.objects.filter(user=user).first()

def home(request):
    return render(request, 'jobs/home.html')

def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        user = User.objects.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
        )
        Profile.objects.create(
            user=user,
            display_name=data['display_name'],
            user_type=data['user_type'],
        )
        messages.success(request, 'Account created. Please login.')
        return redirect('login')
    return render(request, 'jobs/register.html', {'form': form})


def user_login(request):
    form = LoginForm(request.POST or None)
    if form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']

        if '@' in username:
            found = User.objects.filter(email=username).first()
            if found:
                username = found.username

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        form.add_error(None, 'Wrong username/email or password.')
    return render(request, 'jobs/login.html', {'form': form})



def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def profile(request):
    my_profile = get_profile(request.user)
    if my_profile is None:
        return redirect('home')
    form = ProfileForm(request.POST or None, request.FILES or None, instance=my_profile, user_type=my_profile.user_type)
    if form.is_valid():
        form.save()
        messages.success(request, 'Profile saved.')
        return redirect('profile')
    return render(request, 'jobs/profile.html', {'form': form, 'profile': my_profile})


@login_required
def post_job(request):
    my_profile = get_profile(request.user)
    if my_profile is None or my_profile.user_type != 'recruiter':
        messages.error(request, 'Only recruiters can post jobs.')
        return redirect('home')
    form = JobForm(request.POST or None)
    if form.is_valid():
        job = form.save(commit=False)
        job.recruiter = request.user
        job.save()
        messages.success(request, 'Job posted.')
        return redirect('my_jobs')
    return render(request, 'jobs/post_job.html', {'form': form})


@login_required
def my_jobs(request):
    jobs = Job.objects.filter(recruiter=request.user).order_by('-created_at')
    return render(request, 'jobs/my_jobs.html', {'jobs': jobs})


@login_required
def job_list(request):
    query = request.GET.get('q', '')
    jobs = Job.objects.all().order_by('-created_at')
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) |
            Q(category__icontains=query) |
            Q(skills__icontains=query)
        )
    return render(request, 'jobs/job_list.html', {'jobs': jobs, 'query': query})


@login_required
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    my_profile = get_profile(request.user)
    already_applied = Application.objects.filter(job=job, jobseeker=request.user).exists()

    if request.method == 'POST':
        if my_profile and my_profile.user_type == 'jobseeker' and not already_applied:
            Application.objects.create(job=job, jobseeker=request.user)
            messages.success(request, 'You applied for this job.')
        return redirect('job_detail', job_id=job.id)

    applications = []
    if job.recruiter == request.user:
        applications = Application.objects.filter(job=job)
    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'profile': my_profile,
        'already_applied': already_applied,
        'applications': applications,
    })


@login_required
def dashboard(request):
    my_profile = get_profile(request.user)
    if my_profile is None:
        return redirect('home')

    if my_profile.user_type == 'jobseeker':
        my_skills = set(my_profile.skill_list())
        matches = []
        for job in Job.objects.all():
            common = my_skills & set(job.skill_list())
            if common:
                matches.append({'job': job, 'common': sorted(common)})
        return render(request, 'jobs/dashboard_jobseeker.html', {'matches': matches})

    results = []
    seekers = Profile.objects.filter(user_type='jobseeker')
    for job in Job.objects.filter(recruiter=request.user):
        people = []
        for seeker in seekers:
            common = set(job.skill_list()) & set(seeker.skill_list())
            if common:
                people.append({'seeker': seeker, 'common': sorted(common)})
        results.append({'job': job, 'people': people})
    return render(request, 'jobs/dashboard_recruiter.html', {'results': results})
