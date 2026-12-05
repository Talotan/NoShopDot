# SPDX-License-Identifier: GPL-3.0-or-later
"""The minimap button (LibDBIcon): hidden by default, shown from the options tickbox or `/nsd minimap on`."""

BUTTON = "STUB.icons.NoShopDot"
BOX = "ns.minimapBox"
PREFIX = "|cffffd100NoShopDot|r: "


def ev(addon, expr):
    return addon.run(f"return {expr}")


def button_shown(addon):
    return ev(addon, f"{BUTTON}.button:IsShown()")


def show_page(addon):
    addon.run("ns.page:Hide() ns.page:Show()")  # the Settings panel shows the page afresh each time


def ticked(addon):
    return ev(addon, f"{BOX}.box:GetChecked()")


def test_the_button_is_registered_but_hidden_on_a_fresh_install(addon):
    addon.login()
    assert ev(addon, f"{BUTTON}.object.type") == "launcher"
    assert ev(addon, f"{BUTTON}.db == ns.db.minimap")
    assert ev(addon, f"{BUTTON}.object.icon") == r"Interface\AddOns\NoShopDot\media\icon"
    assert ev(addon, "ns.db.minimap.hide") is True
    assert not button_shown(addon)


def test_a_save_from_before_the_button_existed_starts_hidden(addon):
    addon.login({"NoShopDotDB": {"schema": 1, "hide": {"StoreMicroButton": True}}})
    assert ev(addon, "ns.db.minimap.hide") is True
    assert not button_shown(addon)


def test_a_shown_button_stays_shown_with_its_position(addon):
    addon.login({"NoShopDotDB": {"schema": 1, "minimap": {"minimapPos": 196.26, "hide": False}}})
    assert button_shown(addon)
    assert ev(addon, "ns.db.minimap.minimapPos") == 196.26


def test_the_tickbox_shows_and_hides_the_button(addon):
    addon.login()
    show_page(addon)
    assert ev(addon, f"{BOX}.label:GetText()") == "Show minimap button"
    assert ticked(addon) is False and ev(addon, f"{BOX}.box:IsEnabled()") is True
    addon.run(f"{BOX}.box:Click()")
    assert ticked(addon) is True
    assert ev(addon, "ns.db.minimap.hide") is False and button_shown(addon)
    addon.run(f"{BOX}.box:Click()")
    assert ev(addon, "ns.db.minimap.hide") is True and not button_shown(addon)


def test_the_tickbox_follows_slash_and_shift_right_click(addon):
    addon.login()
    addon.slash("minimap on")
    assert button_shown(addon)
    show_page(addon)
    assert ticked(addon) is True
    addon.STUB.mods.shift = True
    addon.run(f"{BUTTON}.object.OnClick(nil, 'RightButton')")
    addon.STUB.mods.shift = False
    assert not button_shown(addon)
    assert any("minimap button hidden. Bring it back with /nsd minimap on." in line for line in addon.chat)
    show_page(addon)
    assert ticked(addon) is False


def test_left_click_opens_the_settings_page(addon):
    addon.login()
    addon.slash("minimap on")
    addon.run(f"{BUTTON}.object.OnClick(nil, 'LeftButton')")
    assert len(addon.list(addon.STUB.settingsOpened)) == 1


def test_without_the_libraries_the_tickbox_is_greyed_out(addon):
    addon.STUB.libs["LibDBIcon-1.0"] = None
    addon.login()
    assert isinstance(ev(addon, "ns.kit.minimapError"), str)
    show_page(addon)
    assert ev(addon, f"{BOX}.box:IsEnabled()") is False
