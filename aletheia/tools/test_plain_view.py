import plain_view


def test_running_twice_leaves_one_block_and_it_sits_inside_the_page():
    once = plain_view.add("<body><h1>m</h1></body>")
    twice = plain_view.add(once)
    assert once == twice
    assert once.count(plain_view.START) == 1 and once.index(plain_view.END) < once.index("</body>")


def test_a_page_with_no_closing_tag_still_gets_it():
    assert plain_view.START in plain_view.add("<h1>m</h1>")


def test_every_area_name_is_plain_and_has_a_line_saying_what_it_is_for():
    assert all(name and why.endswith(".") for name, why in plain_view.NAMES.values())
