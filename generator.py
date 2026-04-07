import random
import string


def _random_string(length=10):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


def generate_stream(total, duplicate_ratio=0.25):
    unique_target = int(total * (1 - duplicate_ratio))
    pool = [_random_string() for _ in range(unique_target)]

    stream = pool[:]
    stream += random.choices(pool, k=total - unique_target)
    random.shuffle(stream)

    return stream, len(pool)