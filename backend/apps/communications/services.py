from .models import Notification


STATUS_MESSAGES = {
    'APPROVED': ('Request approved', 'Your collection request #{request_id} has been approved.'),
    'SCHEDULED': ('Collection scheduled', 'Your collection request #{request_id} has been scheduled.'),
    'ASSIGNED': ('Collector assigned', 'A collection team has been assigned to request #{request_id}.'),
    'IN_PROGRESS': ('Collection started', 'Collection for request #{request_id} is now in progress.'),
    'COMPLETED': ('Collection completed', 'Collection for request #{request_id} has been completed.'),
    'CANCELLED': ('Request cancelled', 'Your collection request #{request_id} has been cancelled.'),
    'REJECTED': ('Request rejected', 'Your collection request #{request_id} was rejected.'),
    'FAILED': ('Collection failed', 'Collection for request #{request_id} could not be completed.'),
}


def notify_request_submitted(request):
    Notification.objects.create(
        recipient=request.customer,
        request=request,
        title='Request submitted',
        message=f'Your collection request #{request.pk} has been submitted for review.',
    )


def notify_request_status(request, status):
    template = STATUS_MESSAGES.get(status)
    if template:
        title, message = template
        Notification.objects.create(
            recipient=request.customer,
            request=request,
            title=title,
            message=message.format(request_id=request.pk),
        )
