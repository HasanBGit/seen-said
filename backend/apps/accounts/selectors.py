from .models import User


def is_radiologist(user_id: int) -> bool:
    return User.objects.filter(id=user_id, role=User.Role.RADIOLOGIST, is_active=True).exists()


def radiologist_ids() -> list[int]:
    radiologists = User.objects.filter(role=User.Role.RADIOLOGIST, is_active=True)
    return list(radiologists.order_by("id").values_list("id", flat=True))


def usernames(user_ids: list[int]) -> dict[int, str]:
    return dict(User.objects.filter(id__in=user_ids).values_list("id", "username"))
