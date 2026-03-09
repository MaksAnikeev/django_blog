import logging

import jwt
from ninja import Router, Body
from ninja.errors import HttpError
from ninja_jwt.tokens import RefreshToken

from django.contrib.auth import authenticate

from main.auth_service import jwt_auth
from users.schemas import RegisterSchemas, LoginSchemas, TokenSchemas, UserGetSchemas
from users.models import User

router = Router(tags=['Auth'])
logger = logging.getLogger(__name__)

@router.post('/register', response=TokenSchemas)
def register(request, payload: RegisterSchemas = Body(...)):
    logger.info("Попытка регистрации: username=%s", payload.username)
    if payload.password != payload.password_confirm:
        logger.warning("Пароли не совпадают для пользователя %s", payload.username)
        raise HttpError(400, 'Пароли не совпадают')
    if User.objects.filter(username=payload.username).exists():
        logger.warning("Пользователь с таким именем уже существует: %s", payload.username)
        raise HttpError(400, 'Пользователь с таким именем уже существует')

    # метод create_user хеширует пароль
    user = User.objects.create_user(
        username=payload.username,
        password=payload.password,
        email=payload.email or '',
        phone_number=payload.phone_number or '',
        telegram_name=payload.telegram_name or '',
    )
    logger.info("Пользователь успешно создан: username=%s, id=%s, email=%s",
                user.username, user.id, user.email)
    refresh = RefreshToken.for_user(user)
    token = {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }
    logger.info("токен для пользователя %s успешно создан", user.username)
    return token


@router.post('/login', response=TokenSchemas)
def login(request, payload: LoginSchemas):
    if not User.objects.filter(username=payload.username).exists():
        logger.warning("Пользователь с таким именем не найден: %s", payload.username)
        raise HttpError(400, 'Пользователь с таким именем не найден')

    user = authenticate(username=payload.username, password=payload.password)
    if user is None:
        logger.warning("Неудачная попытка входа: username=%s (неверный пароль)", payload.username)
        raise HttpError(401, 'Неверный пароль')

    refresh = RefreshToken.for_user(user)
    token = {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }
    logger.info("токен для пользователя %s успешно создан", request.user.username)
    return token


@router.get('/me', response=UserGetSchemas, auth=jwt_auth)
def get_me(request):
    return request.user
