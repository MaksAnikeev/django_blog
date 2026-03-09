# Это тестовое задание по созданию бекенда для блога на Джанго

Технологии
- Python 3.10+
- Django, Django Ninja
- PostgreSQL
- Docker-compose
- Unittest для тестирования

Разработать бэкенд для блога. 

Необходимо реализовать следующий функционал:
Функциональные требования
1. Регистрация и аутентификация
- Пользователь регистрируется через username и password, сервер генерирует токен (256 случайных символов).
- Авторизация через этот токен (в заголовке или body).
- Плюс: использование django-ninja-jwt.
2. CRUD для статей
oСоздание, просмотр, обновление, удаление.
oПользователь может редактировать/удалять только свои статьи.
3. CRUD для комментариев
oСоздание, просмотр, обновление, удаление.
oПользователь может редактировать/удалять только свои комментарии.
4. Админ-панель
oУправление пользователями, статьями, комментариями, категориями.

Дополнительные условия
1. Логирование
2. Тестирование
- Написать минимум 2 теста на каждую ручку (unittest + pytest-django допустимы).
- Использовать TestCase или APIClient для тестирования API.
- Проверка успешных и неудачных случаев.
3. Деплой
- Должен быть Dockerized.
- PostgreSQL поднимается через docker-compose.

# Установка
1. Скачать проект с гитхаба
~~~pycon
git clone https://github.com/MaksAnikeev/django_blog.git
~~~
2. Создать файл `.env` в корне проекта и прописать туда переменные окружения
данные пустой БД в постгри, она создастся автоматически по указанным вами данным
POSTGRES_URL=postgres:
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=

переменные джанго
SECRET_KEY=ключ проекта
DJANGO_SUPERUSER_USERNAME= имя суперюзера для входа в админку
DJANGO_SUPERUSER_PASSWORD=пароль суперюзера для входа в админку
DJANGO_SUPERUSER_EMAIL=адрес электронной почты суперюзера
ALLOWED_HOSTS=доступные хосты, здесь указывается ip сервера

Пример
~~~pycon
POSTGRES_URL=postgres://max:12345@pgdb:5432/blog_db
POSTGRES_DB=blog_db
POSTGRES_USER=max
POSTGRES_PASSWORD=12345

SECRET_KEY='django-insecure-76^5(ife&bf9z$0!3ny5u6@bjy$#u$lt$r11p=@!jt8+h$)5n='
DEBUG=True
DJANGO_SUPERUSER_USERNAME=maks
DJANGO_SUPERUSER_PASSWORD=admin
DJANGO_SUPERUSER_EMAIL=admin@example.com
ALLOWED_HOSTS=localhost,127.0.0.1,backend,nginx

# для локала
# POSTGRES_URL=postgres://max:12345@localhost/test_1
# POSTGRES_DB=test_1
# BASE_MEDIA_URL=http://127.0.0.1:8000
~~~
3. Установить `docker` и `docker compose`
- Установка docker
~~~pycon
sudo apt update
sudo apt install apt-transport-https ca-certificates curl software-properties-common

curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -

sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu focal stable"
sudo apt update

apt-cache policy docker-ce

sudo apt install docker-ce
~~~
При успешном запуске увидите:
~~~pycon
sudo systemctl status docker

● docker.service - Docker Application Container Engine
     Loaded: loaded (/lib/systemd/system/docker.service; enabled; vendor preset: enabled)
     Active: active (running) since Wed 2025-04-30 17:36:56 UTC; 22s ago
TriggeredBy: ● docker.socket
       Docs: https://docs.docker.com
   Main PID: 10629 (dockerd)
      Tasks: 7
     Memory: 43.9M
        CPU: 472ms
     CGroup: /system.slice/docker.service
             └─10629 /usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock
~~~
- Установка docker compose
~~~pycon
apt  install docker-compose

sudo apt-get install docker-compose-plugin
~~~

4. Папки `media`, `static`, `logs` необходимые для работы в корне проекта установятся автоматически

5. файл `.env-test` нужен для запуска тестов и создания тестовой `sqlite` БД 

6. Теперь настройка завершена и можно запускать установку проекта
~~~pycon
docker compose build
~~~
Итог
~~~pycon
 ✔ Network django_blog_default            Created                                                      0.1s
 ✔ Volume "django_blog_collected_static"  Created                                                      0.0s
 ✔ Volume "django_blog_data_db"           Created                                                      0.0s
 ✔ Container pgdb            Created                                                                   0.1s
 ✔ Container django_backend  Created                                                                   0.1s
 ✔ Container nginx           Created 
~~~

~~~pycon
docker compose up
~~~
### Итог
- Начнутся создаваться контейнеры `pgdb, nginx, django_backend`
- При отсутствии ошибок, в браузере вы сможете войти в админ панель:

`http://ip вашего сервера/admin/` по логину и паролю, который вы указали в `.env`

`http://localhost/admin/` - если запускали на локале

## Протестировать создание постов и комментариев можно по адресу
`http://localhost/api/docs#/`

1. Для использования эндпойнтов нужно зарегистрироваться или залогиниться, введя параметры из
.env по суперюзеру

Пример
`http://localhost/api/docs#/Auth/users_api_login`
~~~pycon
{
  "username": "maks",
  "password": "admin"
}
~~~
Полученный `"access"` внести в иконку авторизации в правом верхнем углу
~~~pycon
"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzczMDQ2ODA1LCJpYXQiOjE3NzMwNDMyMDUsImp0aSI6IjFmZDU5NjgzZDRjNTQxODJhNDgxODAzNzg2MjQzOTVlIiwidXNlcl9pZCI6MX0.SovXgtFaxu3e9A-9gHnxis2wcWQvN1fWDg8E_JlOEq0"
~~~
2. Создание объектов, например категорий, можно проводить в админке
`http://localhost/admin/blog/category/`
