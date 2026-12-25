import pytest

from tulisin.exceptions import InvalidURLError
from tulisin.parser import extract_video_id


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://www.youtube.com/watch?v=byotrp2mM_s", "byotrp2mM_s"),
        (
            "https://www.youtube.com/watch?v=byotrp2mM_s&list=PLYOJ6gt4dG-nZsQGAxU7GzVwazw6eGnjY",
            "byotrp2mM_s",
        ),
        ("https://youtu.be/byotrp2mM_s", "byotrp2mM_s"),
        ("https://www.youtube.com/shorts/byotrp2mM_s", "byotrp2mM_s"),
        ("https://www.youtube.com/embed/byotrp2mM_s", "byotrp2mM_s"),
        ("byotrp2mM_s", "byotrp2mM_s"),
        ("  https://youtu.be/byotrp2mM_s  ", "byotrp2mM_s"),
    ],
)
def test_extract_video_id_valid(url: str, expected: str) -> None:
    assert extract_video_id(url) == expected


@pytest.mark.parametrize(
    "invalid_url",
    [
        "",
        "   ",
        "https://example.com",
        "not-a-valid-id",
    ],
)
def test_extract_video_id_invalid(invalid_url: str) -> None:
    with pytest.raises(InvalidURLError):
        extract_video_id(invalid_url)
