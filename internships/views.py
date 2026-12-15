from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import group_required

from .forms import InternshipRequestForm
from .models import InternshipRequest


def requests_visible_to_lecturer(user):
    """Lecturers review requests from their own faculty (department).

    Superusers/Admins, and lecturers with no faculty set, see every request.
    """
    qs = InternshipRequest.objects.select_related('student', 'reviewed_by')
    if user.is_superuser or user.groups.filter(name='Admin').exists() or not user.faculty:
        return qs
    return qs.filter(student__faculty=user.faculty)


# ---------------------------------------------------------------------------
# Student side
# ---------------------------------------------------------------------------

@group_required('Student', allow_superuser=False)
def my_requests(request):
    requests = InternshipRequest.objects.filter(student=request.user).select_related('reviewed_by')
    return render(request, 'internships/my_requests.html', {'requests': requests})


@group_required('Student', allow_superuser=False)
def request_create(request):
    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.student = request.user
            obj.save()
            messages.success(request, f"Request for {obj.position} at {obj.company_name} submitted.")
            return redirect('my_requests')
    else:
        form = InternshipRequestForm()
    return render(request, 'internships/request_form.html', {'form': form})


# ---------------------------------------------------------------------------
# Lecturer side
# ---------------------------------------------------------------------------

@group_required('Lecturer')
def review_queue(request):
    qs = requests_visible_to_lecturer(request.user)
    return render(request, 'internships/review_queue.html', {
        'pending': qs.filter(status=InternshipRequest.Status.PENDING),
        'reviewed': qs.exclude(status=InternshipRequest.Status.PENDING),
    })


@require_POST
@group_required('Lecturer')
def request_decide(request, pk):
    obj = get_object_or_404(requests_visible_to_lecturer(request.user), pk=pk)
    decision = request.POST.get('decision')
    if decision not in ('approve', 'reject'):
        messages.error(request, "Unknown decision.")
        return redirect('review_queue')

    obj.status = InternshipRequest.Status.APPROVED if decision == 'approve' else InternshipRequest.Status.REJECTED
    obj.reviewed_by = request.user
    obj.review_comment = request.POST.get('comment', '').strip()
    obj.save()
    messages.success(request, f"Request #{obj.pk} {obj.get_status_display().lower()}.")
    next_url = request.POST.get('next', '')
    if next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)
    return redirect('review_queue')


# ---------------------------------------------------------------------------
# Lab 06 Part 4: REST API with DRF Generic Views
# ---------------------------------------------------------------------------

from rest_framework import generics  # noqa: E402
from rest_framework.exceptions import ValidationError  # noqa: E402

from .serializers import InternshipRequestSerializer  # noqa: E402


# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    queryset = InternshipRequest.objects.select_related('student')
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        """Challenge B: optional ?status=PENDING|APPROVED|REJECTED filter."""
        queryset = super().get_queryset()
        status_param = self.request.query_params.get('status')
        if status_param:
            status_param = status_param.upper()
            if status_param not in InternshipRequest.Status.values:
                raise ValidationError({'status': f'Must be one of {InternshipRequest.Status.values}.'})
            queryset = queryset.filter(status=status_param)
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.select_related('student')
    serializer_class = InternshipRequestSerializer
