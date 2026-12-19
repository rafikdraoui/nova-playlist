from dataclasses import dataclass
from html.parser import HTMLParser

TagAttr = tuple[str, str | None]


@dataclass
class Song:
    artist: str
    title: str
    time: str

    def __str__(self) -> str:
        return f"{self.time}  {self.artist} — {self.title}"


class NovaParser(HTMLParser):
    """Extract one song per playlist item on Radio Nova's website.

    Example of expected markup for a single song:

        <div class="wwt-play-item">
            <span class="wwt-play-time">03:07</span>
            <div class="wwt-play-meta">
                <a class="wwt-play-title wwt-track-link">SUNFLOWER RIVER BLUES</a>
                <a class="wwt-play-artist wwt-track-link">JOHN FAHEY</a>
            </div>
        </div>
    """

    def __init__(self) -> None:
        super().__init__()
        self.songs: list[Song] = []

        self._current_song: dict[str, str] = {}
        self._div_depth = 0
        self._field: str | None = None
        self._field_tag: str | None = None

    def handle_starttag(self, tag: str, attrs: list[TagAttr]) -> None:
        if tag == "div":
            if has_class("wwt-play-item", attrs):
                # Start a new song
                self._div_depth = 1
                self._current_song = {}
                self._field = None
                self._field_tag = None
            elif self._div_depth > 0:
                self._div_depth += 1
            return

        if self._div_depth == 0:
            # We're outside a playlist item
            return

        for field in ("time", "title", "artist"):
            if has_class(f"wwt-play-{field}", attrs):
                # Start capturing field
                self._field = field
                self._field_tag = tag
                self._current_song[field] = ""
                break

    def handle_data(self, data: str) -> None:
        if self._field:
            self._current_song[self._field] += data

    def handle_endtag(self, tag: str) -> None:
        field = self._field
        if field and tag == self._field_tag:
            # Finish capturing field
            self._current_song[field] = self._current_song[field].strip().lower()
            self._field = None
            self._field_tag = None

        if tag == "div" and self._div_depth > 0:
            self._div_depth -= 1

            # Only the outermost </div> closes the playlist item.
            if self._div_depth == 0 and is_complete_song(self._current_song):
                self.songs.append(Song(**self._current_song))


def has_class(name: str, attrs: list[TagAttr]) -> bool:
    return any(
        name in value.split() for key, value in attrs if key == "class" and value
    )


def is_complete_song(raw_song: dict[str, str]) -> bool:
    return all(raw_song.get(attr) for attr in ("artist", "title", "time"))
