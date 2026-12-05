# SPDX-License-Identifier: GPL-3.0-or-later
"""The options page in the game's Settings (a copy of the micro menu with a tickbox above each button), the slash
commands and the addon compartment."""

from helpers import alpha, rows

PAGE = "ns.page"
STRIP = ["Character", "Guild", "Adventure guide", "Shop", "Game menu", "ProbeExtra"]


def show_page(addon):
    addon.run(f"{PAGE}:Hide() {PAGE}:Show()")  # the Settings panel shows the page afresh each time


def opened(addon):
    return len(addon.list(addon.STUB.settingsOpened))


def cell(addon, label):
    return next(c for c in addon.list(addon.ns.cells) if c.label == label)


def tooltip(addon):
    return addon.list(addon.STUB.tooltipLines(addon.G.GameTooltip))


def test_the_page_is_registered_in_the_addons_settings(addon):
    addon.login()
    assert addon.STUB.settingsCategory.name == "NoShopDot"
    assert addon.run(f"return STUB.settingsCategory.frame == {PAGE}") is True
    assert addon.run(f"return {PAGE}:IsShown()") is False


def test_slash_opens_and_closes_the_settings_page(addon):
    addon.login()
    addon.slash("")
    assert opened(addon) == 1 and addon.run("return SettingsPanel:IsShown()") is True
    addon.run(f"{PAGE}:Show()")  # the panel shows our canvas
    addon.slash("", "NOSHOPDOT")
    assert addon.run("return SettingsPanel:IsShown()") is False
    assert addon.errors == []


def test_compartment_opens_the_settings_page(addon):
    addon.login()
    addon.run('NoShopDot_OnAddonCompartmentClick(nil, "LeftButton")')
    assert opened(addon) == 1
    assert addon.errors == []


def test_the_strip_follows_the_micro_menu_with_every_dot_but_the_shop_ticked(addon):
    addon.login()
    assert rows(addon) == {}
    show_page(addon)
    assert list(rows(addon)) == STRIP  # layout order; the hidden Housing button and the dotless Help are left out
    assert {label for label, row in rows(addon).items() if row.box.GetChecked(row.box)} == set(STRIP) - {"Shop"}
    show_page(addon)
    assert len(rows(addon)) == len(STRIP)  # built once
    assert addon.errors == []


def test_the_icons_are_the_buttons_own_art(addon):
    addon.login()
    show_page(addon)
    shop = cell(addon, "Shop").art.icon
    assert shop.GetAtlas(shop) == "UI-HUD-MicroMenu-Shop-Up"
    guild = cell(addon, "Guild").art.icon
    assert guild.GetAtlas(guild) == "UI-HUD-MicroMenu-GuildCommunities-GuildColor-Up"
    r, g, b, _ = guild.GetVertexColor(guild)
    assert (round(r, 2), round(g, 2), round(b, 2)) == (0.2, 0.4, 0.9)
    character = cell(addon, "Character").art
    assert character.portrait.GetTexture(character.portrait) == "portrait:player"
    probe = cell(addon, "ProbeExtra").art.icon
    assert probe.GetTexture(probe) == "Interface\\Icons\\INV_Misc_QuestionMark"
    glow = cell(addon, "Shop").art.GetHighlightTexture(cell(addon, "Shop").art)
    assert glow.GetAtlas(glow) == "UI-HUD-MicroMenu-Shop-Mouseover"
    before = addon.G.PORTRAITS
    show_page(addon)
    assert addon.G.PORTRAITS == before + 1  # the portrait follows the player on each show
    assert addon.errors == []


def test_unticking_hides_a_dot_and_ticking_shows_it_again(addon):
    addon.login()
    show_page(addon)
    guild = rows(addon)["Guild"]
    guild.box.Click(guild.box)
    assert alpha(addon, "GuildMicroButton") == 0
    assert addon.ns.db.hide.GuildMicroButton is True
    guild.box.Click(guild.box)
    assert alpha(addon, "GuildMicroButton") == 1
    assert addon.ns.db.hide.GuildMicroButton is False
    shop = rows(addon)["Shop"]
    shop.box.Click(shop.box)
    assert alpha(addon, "StoreMicroButton") == 1
    assert addon.ns.db.hide.StoreMicroButton is False


def test_clicking_an_icon_toggles_its_tickbox(addon):
    addon.login()
    show_page(addon)
    art = cell(addon, "Adventure guide").art
    art.Click(art)
    assert addon.ns.db.hide.EJMicroButton is True
    assert alpha(addon, "EJMicroButton") == 0
    assert rows(addon)["Adventure guide"].box.GetChecked(rows(addon)["Adventure guide"].box) is False


def test_with_nodots_on_the_strip_is_shown_but_disabled(addon):
    addon.run("STUB.addons.NoDots = { headers = {}, loaded = true }")
    addon.login()
    show_page(addon)
    shop = cell(addon, "Shop")
    assert shop.row.box.IsEnabled(shop.row.box) is False
    assert shop.art.IsEnabled(shop.art) is False
    assert shop.row.box.GetChecked(shop.row.box) is False  # the saved choice still shows
    assert addon.errors == []


def test_tickbox_and_icon_tooltips_name_the_button(addon):
    addon.login()
    show_page(addon)
    shop = cell(addon, "Shop")
    addon.STUB.run(shop.row.box, "OnEnter")
    assert tooltip(addon) == ["Shop"]
    addon.STUB.run(shop.row.box, "OnLeave")
    addon.STUB.run(cell(addon, "Guild").art, "OnEnter")
    assert tooltip(addon) == ["Guild"]
    assert addon.errors == []


def test_status_reports_the_dots(addon):
    addon.login()
    addon.slash("status")
    lines = "\n".join(addon.list(addon.ns.kit.StatusLines()))
    assert "Dots: 1 of 7 dots hidden" in lines
    assert addon.errors == []


def test_a_failed_build_records_one_error_and_leaves_no_strip(addon):
    addon.login()
    addon.ns.kit.UI.Checkbox = addon.run("return function() error('boom') end")
    show_page(addon)
    assert addon.ns.kit.errorCount == 1
    show_page(addon)
    assert addon.ns.kit.errorCount == 1
    assert rows(addon) == {}
