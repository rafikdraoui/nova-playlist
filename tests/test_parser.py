from pathlib import Path

import pytest

from nova_playlist.parser import NovaParser, Song, TagAttr, has_class, is_complete_song

datadir = Path(__file__).parent / "testdata"


def test_parser() -> None:
    data = """
        <html>
            <body>
                <div class="wwt-play-item">
                    <span class="wwt-play-time">03:07</span>
                    <div class="wwt-play-meta">
                        <a class="wwt-play-title wwt-track-link">SUNFLOWER RIVER BLUES</a>
                        <a class="wwt-play-artist wwt-track-link">JOHN FAHEY</a>
                    </div>
                </div>

                <div class="wwt-play-item">
                    <span class="wwt-play-time">03:05</span>
                    <div class="wwt-play-meta">
                        <a class="wwt-track-link wwt-play-title"> FUNERAL DO LAVRADOR </a>
                        <span class="wwt-play-artist">ZELIA BARBOSA</span>
                    </div>
                </div>
            </body>
        </html>
    """

    parser = NovaParser()
    parser.feed(data)

    assert parser.songs == [
        Song(artist="john fahey", title="sunflower river blues", time="03:07"),
        Song(artist="zelia barbosa", title="funeral do lavrador", time="03:05"),
    ]


@pytest.mark.parametrize(
    "title", ["", '<a class="wwt-play-title wwt-track-link">   </a>']
)
def test_parser_incomplete_data(title: str) -> None:
    # As above, but the first song's title is missing or blank.
    data = f"""
        <html>
            <body>
                <div class="wwt-play-item">
                    <span class="wwt-play-time">03:07</span>
                    <div class="wwt-play-meta">
                        {title}
                        <a class="wwt-play-artist wwt-track-link">JOHN FAHEY</a>
                    </div>
                </div>

                <div class="wwt-play-item">
                    <span class="wwt-play-time">03:05</span>
                    <div class="wwt-play-meta">
                        <a class="wwt-track-link wwt-play-title"> FUNERAL DO LAVRADOR </a>
                        <span class="wwt-play-artist">ZELIA BARBOSA</span>
                    </div>
                </div>
            </body>
        </html>
    """

    parser = NovaParser()
    parser.feed(data)

    assert parser.songs == [
        Song(artist="zelia barbosa", title="funeral do lavrador", time="03:05"),
    ]


def test_parser_appends_song_on_playlist_item_close() -> None:
    parser = NovaParser()
    parser.feed("""
        <div class="wwt-play-item">
            <span class="wwt-play-time">03:07</span>
            <div class="wwt-play-meta">
                <a class="wwt-play-title">SUNFLOWER RIVER BLUES</a>
                <a class="wwt-play-artist">JOHN FAHEY</a>
            </div>
    """)

    assert parser.songs == []

    parser.feed("</div>")

    assert parser.songs == [
        Song(artist="john fahey", title="sunflower river blues", time="03:07"),
    ]


def test_real_data() -> None:
    data = Path(datadir / "actual-full-page.html").read_text(encoding="utf-8")

    parser = NovaParser()
    parser.feed(data)

    expected = [
        Song(artist="josé gonzález", title="a perfect storm", time="17:49"),
        Song(artist="sade", title="kiss of life", time="17:45"),
        Song(artist="plaid", title="dancers", time="17:40"),
        Song(artist="erykah badu", title="u don't have to call", time="17:38"),
        Song(
            artist="erykah badu`the alchemist`westside un",
            title="no i.d. (feat. westside gunn)",
            time="17:34",
        ),
        Song(artist="aretha franklin", title="a change is gonna come", time="17:30"),
        Song(artist="fela kuti", title="he miss road", time="17:19"),
        Song(artist="laventure", title="little dog", time="17:15"),
        Song(artist="lion babe", title="hot honey (downtempo mix)", time="17:12"),
        Song(artist="cypress hill", title="yo quiero fumar", time="17:09"),
        Song(artist="pagan", title="paigon", time="17:06"),
        Song(artist="curtis mayfield", title="the makings of you (live)", time="17:03"),
        Song(artist="oko ebombo", title="african star", time="16:57"),
        Song(artist="keith murray", title="candi bar", time="16:54"),
        Song(artist="forever pavot", title="les cordes", time="16:51"),
        Song(artist="minnie riperton", title="lovin'you", time="16:48"),
        Song(artist="caribou", title="silver", time="16:42"),
        Song(artist="marvin gaye", title="a funky space reincarnation", time="16:37"),
        Song(artist="john clagier", title="icing", time="16:35"),
        Song(artist="herbie hancock", title="watermelon man", time="16:31"),
    ]
    assert parser.songs == expected


@pytest.mark.parametrize(
    ("name", "attrs", "expected"),
    [
        ("hello", [("class", "hello")], True),
        ("hello", [("class", "world hello")], True),
        ("hello", [("class", "hello-world")], False),
        ("hello", [("class", None)], False),
        ("hello", [("class", "world")], False),
        ("hello", [("aria-label", "hello")], False),
    ],
)
def test_has_class(name: str, attrs: list[TagAttr], expected: bool) -> None:
    assert has_class(name, attrs) == expected


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"artist": "hello", "title": "world", "time": "01:23"}, True),
        ({"artist": "hello", "time": "01:23"}, False),
        ({}, False),
        ({"artist": "hello", "title": "world", "time": ""}, False),
    ],
)
def test_is_complete_song(data: dict[str, str], expected: bool) -> None:
    assert is_complete_song(data) == expected
