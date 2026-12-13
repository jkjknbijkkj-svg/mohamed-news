"""The collage design alternates with the classic one and renders its template."""

from jinja2 import Environment, FileSystemLoader, select_autoescape

from newsbot.config import TEMPLATES_DIR
from newsbot.pipeline import next_news_style
from newsbot.render import CATEGORY_STYLE, VISUALS, latin_bdi, pick_visual, split_hot_word


class FakeState:
    def __init__(self, published):
        self.data = {"published": published}


def test_rotates_post_by_post():
    assert next_news_style(FakeState([])) == "classic"
    # Posts from before the new styles have no "style" key: they count as classic.
    assert next_news_style(FakeState([{"category": "ai"}])) == "collage"
    assert next_news_style(FakeState([{"category": "ai", "style": "classic"}])) == "collage"
    assert next_news_style(FakeState([{"category": "ai", "style": "collage"}])) == "sky"
    assert next_news_style(FakeState([{"category": "ai", "style": "sky"}])) == "classic"
    assert next_news_style(FakeState([{"category": "ai", "style": "gone"}])) == "collage"


def test_github_and_weekly_posts_do_not_break_the_rotation():
    published = [
        {"category": "companies", "style": "sky"},
        {"category": "github"},
        {"category": "weekly"},
    ]
    assert next_news_style(FakeState(published)) == "classic"


def test_last_word_is_the_red_one():
    assert split_hot_word("مايكروسوفت تطلق نموذجًا جديدًا") == ("مايكروسوفت تطلق نموذجًا", "جديدًا")
    assert split_hot_word("كلمة") == ("كلمة", "")


def _render(art, visual="chip"):
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=select_autoescape(["html"]))
    env.filters["bdi"] = latin_bdi
    return env.get_template("news_collage.html").render(
        font_css="", wordmark="محمد نيوز", handle="@mohamed.news", style=CATEGORY_STYLE["ai"],
        headline_head="OpenAI تكشف عن نموذج", headline_hot="جديد", summary="ملخص <b>قصير</b>",
        source_name="The Verge", art=art, visual=visual,
    )


def test_template_uses_gemini_art_or_its_own_drawing():
    with_art = _render("data:image/jpeg;base64,AAAA")
    assert '<img src="data:image/jpeg;base64,AAAA"' in with_art
    assert "cut out of paper" not in with_art
    without = _render("")
    assert "cut out of paper" in without and "<img" not in without
    assert '<span class="hot">جديد</span>' in without
    assert "<b>" not in without  # summary text is escaped


def test_numbers_and_full_stops_keep_their_order():
    out = str(latin_bdi("بقيمة 2,800,080 دولار من بورصة TSX-V."))
    assert '<bdi dir="ltr">2,800,080</bdi>' in out
    assert '<bdi dir="ltr">TSX-V</bdi>.' in out
    assert '<bdi dir="ltr">C++</bdi>' in str(latin_bdi("لغة C++ مثلا"))


def test_every_visual_draws_something_of_its_own():
    drawings = {}
    for visual in VISUALS:
        html = _render("", visual)
        start = html.index("cut out of paper")
        drawings[visual] = html[start:html.index("</svg>", start)]
        assert "<rect" in drawings[visual] or "<path" in drawings[visual] or "<circle" in drawings[visual]
    assert len(set(drawings.values())) == len(VISUALS)


def test_visual_choice():
    assert pick_visual("robot", "", "ai") == "robot"
    assert pick_visual("nonsense", "Nvidia unveils a new GPU", "companies") == "chip"
    assert pick_visual("", "Canada and India sign a trade agreement", "companies") == "deal"
    assert pick_visual("", "Quiet day", "ecommerce") == "cart"


def _render_sky(visual="chip", art=""):
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=select_autoescape(["html"]))
    env.filters["bdi"] = latin_bdi
    return env.get_template("news_sky.html").render(
        font_css="", wordmark="محمد نيوز", handle="@mohamed.news", style=CATEGORY_STYLE["ai"],
        headline="OpenAI تكشف عن نموذج جديد", summary="ملخص <b>قصير</b>",
        source_name="The Verge", art=art, visual=visual,
    )


def test_sky_template_draws_the_story_in_the_profile_colours():
    html = _render_sky("robot")
    assert "#172457" in html and "#19b6c9" in html  # navy and teal from the profile picture
    assert "#d0201b" not in html  # none of the collage red
    assert '<bdi dir="ltr">OpenAI</bdi>' in html
    assert "<b>" not in html
    assert "<img" not in html
    assert '<img src="data:image/jpeg;base64,AAAA"' in _render_sky("robot", "data:image/jpeg;base64,AAAA")


def test_collage_keeps_its_own_colours():
    assert "#d0201b" in _render("", "robot")
