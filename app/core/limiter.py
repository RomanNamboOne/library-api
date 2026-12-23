from slowapi import Limiter
from slowapi.util import get_remote_address

throttler = Limiter(key_func=get_remote_address)