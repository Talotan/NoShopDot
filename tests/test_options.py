# SPDX-License-Identifier: GPL-3.0-or-later
"""The options page in the game's Settings (a copy of the micro menu with a tickbox above each button), the slash
commands and the addon compartment."""

from helpers import alpha, rows

PAGE = "ns.page"
STRIP = ["Character", "Quest log", "Guild", "Group finder", "Collections", "Shop", "Game menu", "ProbeExtra"]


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
    assert list(rows(addon)) == STRIP  # layout order; hidden PVP, dotless Help and EJ (not on Forever) are left out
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
    for label, atlas in [
        ("Quest log", "UI-HUD-MicroMenu-Questlog-Up"),  # no normal texture: textureName
        ("Collections", "UI-HUD-MicroMenu-Collections-Up"),  # the mouseover atlas with -Up
        ("Group finder", "UI-HUD-MicroMenu-Groupfinder-Mouseover"),  # only the mouseover atlas exists
    ]:
        icon = cell(addon, label).art.icon
        assert icon.GetAtlas(icon) == atlas, label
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
    art = cell(addon, "Quest log").art
    art.Click(art)
    assert addon.ns.db.hide.QuestLogMicroButton is True
    assert alpha(addon, "QuestLogMicroButton") == 0
    assert rows(addon)["Quest log"].box.GetChecked(rows(addon)["Quest log"].box) is False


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
    assert "Dots: 1 of 9 dots hidden" in lines
    assert addon.errors == []


def test_a_failed_build_records_one_error_and_leaves_no_strip(addon):
    addon.login()
    addon.ns.kit.UI.Checkbox = addon.run("return function() error('boom') end")
    show_page(addon)
    assert addon.ns.kit.errorCount == 1
    show_page(addon)
    assert addon.ns.kit.errorCount == 1
    assert rows(addon) == {}


def test_the_debug_log_names_each_icons_source(addon):
    addon.login()
    addon.ns.kit.SetDebug(True)
    show_page(addon)
    log = "\n".join(addon.list(addon.ns.kit.LogLines()))
    for line in [
        "ICON button=CharacterMicroButton source=portrait",
        "ICON button=QuestLogMicroButton source=textureName",
        "ICON button=GuildMicroButton source=normal",
        "ICON button=LFDMicroButton source=mouseover",
        "ICON button=CollectionsMicroButton source=highlight",
        "ICON button=ProbeExtraMicroButton source=fallback",
    ]:
        assert line in log


def test_the_game_menu_keeps_its_performance_bar_and_its_latency_tint(addon):
    addon.login()
    show_page(addon)
    perf = cell(addon, "Game menu").art.perf
    assert perf.GetTexture(perf) == r"Interface\MainMenuBar\UI-MainMenuBar-PerformanceBar"
    assert tuple(round(v, 2) for v in perf.GetVertexColor(perf)[:3]) == (1, 0, 0)
    addon.run("MainMenuMicroButton.MainMenuBarPerformanceBar:SetVertexColor(0, 1, 0)")  # latency improved
    show_page(addon)
    assert tuple(round(v, 2) for v in perf.GetVertexColor(perf)[:3]) == (0, 1, 0)
    assert cell(addon, "Shop").art.perf is None


def test_the_resting_art_is_copied_while_a_button_shows_pushed_or_disabled(addon):
    """The strip is built while Settings is open: Blizzard shows the Game menu button pushed (Background and normal
    texture hidden) and may disable others. The page still copies each button's resting art."""
    addon.login()
    addon.run(
        "MainMenuMicroButton.Background:Hide() MainMenuMicroButton:GetNormalTexture():Hide() "
        "GuildMicroButton:GetNormalTexture():Hide()"
    )
    addon.ns.kit.SetDebug(True)
    show_page(addon)
    game = cell(addon, "Game menu").art
    assert game.background.GetAtlas(game.background) == "UI-HUD-MicroMenu-ButtonBG-Up"
    assert game.icon.GetAtlas(game.icon) == "UI-HUD-MicroMenu-GameMenu-Up"
    log = "\n".join(addon.list(addon.ns.kit.LogLines()))
    assert "ICON button=MainMenuMicroButton source=normal" in log
    assert "ICON button=GuildMicroButton source=normal" in log


def test_a_pushed_buttons_hover_glow_is_its_resting_one(addon):
    """Pushed, the Game menu's highlight is its pressed -Down art; the page uses the resting -Mouseover glow."""
    addon.login()
    addon.run(
        'STUB.atlases["UI-HUD-MicroMenu-GameMenu-Down"] = { width = 32, height = 40, file = 0 } '
        'MainMenuMicroButton:SetHighlightAtlas("UI-HUD-MicroMenu-GameMenu-Down")'
    )
    show_page(addon)
    art = cell(addon, "Game menu").art
    glow = art.GetHighlightTexture(art)
    assert glow.GetAtlas(glow) == "UI-HUD-MicroMenu-GameMenu-Mouseover"
    quest = cell(addon, "Quest log").art  # textureName names the resting glow directly
    glow = quest.GetHighlightTexture(quest)
    assert glow.GetAtlas(glow) == "UI-HUD-MicroMenu-Questlog-Mouseover"
