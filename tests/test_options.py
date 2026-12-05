# SPDX-License-Identifier: GPL-3.0-or-later
"""The options window, the slash commands and the addon compartment."""

from helpers import alpha, rows


def test_slash_opens_the_window_with_a_row_per_dot(addon):
    addon.login()
    addon.slash("")
    assert addon.run("return NoShopDotOptions:IsShown()") is True
    assert addon.run("return NoShopDotOptions.TitleContainer.TitleText:GetText()") == "NoShopDot"
    assert sorted(rows(addon)) == sorted(["Character", "Guild", "Adventure guide", "Shop", "Game menu", "ProbeExtra"])
    addon.slash("", "NOSHOPDOT")
    assert addon.run("return NoShopDotOptions:IsShown()") is False
    assert addon.errors == []


def test_rows_start_with_only_the_shop_ticked(addon):
    addon.login()
    addon.slash("")
    ticked = {label for label, row in rows(addon).items() if row.box.GetChecked(row.box)}
    assert ticked == {"Shop"}


def test_ticking_a_row_hides_its_dot_and_unticking_brings_it_back(addon):
    addon.login()
    addon.slash("")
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


def test_compartment_opens_the_window(addon):
    addon.login()
    addon.run('NoShopDot_OnAddonCompartmentClick(nil, "LeftButton")')
    assert addon.run("return NoShopDotOptions:IsShown()") is True


def test_status_reports_the_dots(addon):
    addon.login()
    addon.slash("status")
    lines = "\n".join(addon.list(addon.ns.kit.StatusLines()))
    assert "Dots: 1 of 6 dots hidden" in lines
    assert addon.errors == []


def test_a_failed_build_leaves_no_window(addon):
    addon.login()
    addon.ns.kit.UI.Checkbox = addon.run("return function() error('boom') end")
    addon.slash("")
    assert addon.run("return NoShopDotOptions == nil or not NoShopDotOptions:IsShown()")
    assert addon.ns.kit.errorCount == 1
    addon.slash("")
    assert addon.ns.kit.errorCount == 1
    assert addon.run("return NoShopDotOptions == nil or not NoShopDotOptions:IsShown()")
