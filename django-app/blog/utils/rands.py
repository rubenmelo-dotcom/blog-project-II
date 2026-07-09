import string
from random import SystemRandom
from django.utils.text import slugify


def random_letters(k=5):
    return ''.join(SystemRandom().choice(
        string.ascii_lowercase + string.digits,
        k=k
    ))


def slugfy_new(text):
    return slugify(text) + '-' + random_letters()