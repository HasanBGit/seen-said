from .models import User


def is_radiologist(user_id: int) -> bool:
    return User.objects.filter(id=user_id, role=User.Role.RADIOLOGIST, is_active=True).exists()


def radiologist_ids() -> list[int]:
    radiologists = User.objects.filter(role=User.Role.RADIOLOGIST, is_active=True)
    return list(radiologists.order_by("id").values_list("id", flat=True))
