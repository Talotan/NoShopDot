# SPDX-License-Identifier: GPL-3.0-or-later
"""The options page in the game's Settings, the slash commands and the addon compartment."""

from helpers import alpha, rows

PAGE = "ns.page"


def show_page(addon):
    addon.run(f"{PAGE}:Hide() {PAGE}:Show()")  # the Settings panel shows the page afresh each time


def opened(addon):
    return len(addon.list(addon.STUB.settingsOpened))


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


def test_rows_are_built_on_first_show_with_only_the_shop_ticked(addon):
    addon.login()
    assert rows(addon) == {}
    show_page(addon)
    labels = rows(addon)
    assert sorted(labels) == sorted(["Character", "Guild", "Adventure guide", "Shop", "Game menu", "ProbeExtra"])
    assert {label for label, row in labels.items() if row.box.GetChecked(row.box)} == {"Shop"}
    show_page(addon)
    assert len(rows(addon)) == 6  # built once
    assert addon.errors == []


def test_ticking_a_row_hides_its_dot_and_unticking_brings_it_back(addon):
    addon.login()
    show_page(addon)
    row = rows(addon)["Guild"]
    row.box.Click(row.box)
    assert alpha(addon, "GuildMicroButton") == 0
    assert addon.ns.db.hide.GuildMicroButton is True
    row.box.Click(row.box)
    assert alpha(addon, "GuildMicroButton") == 1
    assert addon.ns.db.hide.GuildMicroButton is False
    shop = rows(addon)["Shop"]
    shop.box.Click(shop.box)
    assert alpha(addon, "StoreMicroButton") == 1
    assert addon.ns.db.hide.StoreMicroButton is False


def test_status_reports_the_dots(addon):
    addon.login()
    addon.slash("status")
    lines = "\n".join(addon.list(addon.ns.kit.StatusLines()))
    assert "Dots: 1 of 6 dots hidden" in lines
    assert addon.errors == []


def test_a_failed_build_records_one_error_and_leaves_no_rows(addon):
    addon.login()
    addon.ns.kit.UI.Checkbox = addon.run("return function() error('boom') end")
    show_page(addon)
    assert addon.ns.kit.errorCount == 1
    show_page(addon)
    assert addon.ns.kit.errorCount == 1
    assert rows(addon) == {}
