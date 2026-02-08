import re
import zoneinfo
from datetime import datetime, timedelta
from importlib.metadata import version
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .parser import NovaParser, Song

song_time_re = re.compile(r"([01]\d|2[0-3]):[0-5]\d")


def get_playlist(url: str, local_tz: zoneinfo.ZoneInfo, offset: int) -> list[Song]:

    try:
        # Using POST ensures that the CDN cache is bypassed and that the latest
        # content is retrieved.
        request = Request(
            url=url,
            headers={"User-Agent": f"nova-playlist/{version('nova-playlist')}"},
            method="POST",
        )
    except ValueError as exc:
        raise NovaError(f"Invalid playlist URL: {url}") from exc

    try:
        with urlopen(request) as resp:
            raw_data = resp.read()
    except HTTPError as exc:
        raise NovaError(f"Error response from {url} with code {exc.code}") from exc
    except (URLError, ValueError) as exc:
        raise NovaError(f"Could not make request: {exc}") from exc

    try:
        data = raw_data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise NovaError(f"Could not decode response data: {exc}") from exc

    parser = NovaParser()
    parser.feed(data)
    songs = parser.songs
    for song in songs:
        song.time = localize(song.time, local_tz, offset)
    return songs


def localize(song_time: str, local_tz: zoneinfo.ZoneInfo, offset: int) -> str:
    if song_time_re.fullmatch(song_time) is None:
        return f"[invalid time: {song_time!r}]"

    hour, minute = song_time.split(":")

    paris_time = datetime.now(tz=zoneinfo.ZoneInfo("Europe/Paris"))
    paris_song_time = paris_time.replace(hour=int(hour), minute=int(minute))

    local_song_time = paris_song_time.astimezone(local_tz)
    display_time = local_song_time + timedelta(minutes=offset)

    return display_time.strftime("%H:%M")


class NovaError(RuntimeError): ...
