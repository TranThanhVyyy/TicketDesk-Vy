"""Append-only application activity; raw fixtures and bulk operations are explicit exceptions."""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from config.audit_actor import current_actor

from .models import Comment, Ticket, TicketActivity

FIELDS = ("title", "description", "status", "priority", "assignee_id", "category_id")


@receiver(pre_save, sender=Ticket)
def remember_activity_before(sender, instance, raw=False, using=None, **kwargs):
    if not raw:
        instance._activity_before = (
            Ticket.objects.using(using)
            .select_for_update()
            .filter(pk=instance.pk)
            .values(*FIELDS)
            .first()
            if instance.pk
            else None
        )


@receiver(post_save, sender=Ticket)
def record_ticket_activity(sender, instance, created, raw=False, using=None, **kwargs):
    if raw:
        return
    before = getattr(instance, "_activity_before", None) or {}
    persisted = Ticket.objects.using(using).values(*FIELDS).get(pk=instance.pk)
    changed = {field: value for field, value in persisted.items() if before.get(field) != value}
    if not created and not changed:
        return
    actor = getattr(instance, "_audit_actor", None) or current_actor()
    actor_id = actor.pk if actor else instance.created_by_id if created else None
    action = "created" if created else "updated"
    if not created and "status" in changed:
        action = "closed" if changed["status"] == Ticket.Status.CLOSED else "status_changed"
    elif not created and "assignee_id" in changed:
        action = "assigned"
    TicketActivity.objects.using(using).create(
        ticket_id=instance.pk,
        actor_id=actor_id,
        action=getattr(instance, "_audit_action", None) or action,
        before={field: before.get(field) for field in changed} if not created else {},
        after=changed,
        reason=getattr(instance, "_audit_reason", ""),
    )


@receiver(post_save, sender=Comment)
def record_comment_activity(sender, instance, created, raw=False, using=None, **kwargs):
    if created and not raw:
        TicketActivity.objects.using(using).create(
            ticket_id=instance.ticket_id,
            actor_id=instance.author_id,
            action="commented",
            after={"comment_id": instance.pk},
        )
