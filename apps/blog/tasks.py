from celery import shared_task
from django.core.mail import send_mail

from apps.blog.models import Comment

@shared_task
def send_new_comment_email(comment_id: int) -> None:
    try:
        comment = Comment.objects.select_related(
            "post__author",
            "author"
        ).get(pk=comment_id)
    except Comment.DoesNotExist:
        return

    if comment.author_id == comment.post.author_id:
        return

    post = comment.post
    commenter = comment.author

    subject = f'New comment on "{post.title}"'
    message = (
        f'{commenter.first_name} {commenter.last_name}'
        f'commented on your post.\n\n'
        f'Comment:\n{comment.body}'
    )

    send_mail(
        subject,
        message,
        None,
        [post.author.email],
    )
    