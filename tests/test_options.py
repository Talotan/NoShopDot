# SPDX-License-Identifier: GPL-3.0-or-later
"""The options window, the slash commands and the addon compartment."""

from helpers import alpha, rows


def test_ndc_opens_the_window_with_a_row_per_dot(addon):
    addon.login()
    addon.slash("")
    assert addon.run("return NoDotsCustomOptions:IsShown()") is True
    assert addon.run("return NoDotsCustomOptions.TitleContainer.TitleText:GetText()") == "NoDots-Custom"
    assert sorted(rows(addon)) == sorted(["Character", "Guild", "Adventure guide", "Game menu", "ProbeExtra"])
    addon.slash("", "NODOTSCUSTOM")
    assert addon.run("return NoDotsCustomOptions:IsShown()") is False
    assert addon.errors == []


def test_unticking_a_row_brings_the_dot_back(addon):
    addon.login()
    addon.slash("")
    row = rows(addon)["Guild"]
    assert row.box.GetChecked(row.box)
    row.box.Click(row.box)
    assert alpha(addon, "GuildMicroButton") == 1
    assert addon.ns.db.shown.GuildMicroButton is True
    row.box.Click(row.box)
    assert alpha(addon, "GuildMicroButton") == 0
    assert addon.ns.db.shown.GuildMicroButton is None


def test_compartment_opens_the_window(addon):
    addon.login()
    addon.run('NoDotsCustom_OnAddonCompartmentClick(nil, "LeftButton")')
    assert addon.run("return NoDotsCustomOptions:IsShown()") is True


def test_status_reports_the_dots(addon):
    addon.login()
    addon.slash("status")
    lines = "\n".join(addon.list(addon.ns.kit.StatusLines()))
    assert "Dots: 5 of 5 dots hidden" in lines
    assert addon.errors == []


def test_a_failed_build_leaves_no_window(addon):
    addon.login()
    addon.ns.kit.UI.Checkbox = addon.run("return function() error('boom') end")
    addon.slash("")
    assert addon.run("return NoDotsCustomOptions == nil or not NoDotsCustomOptions:IsShown()")
    assert addon.ns.kit.errorCount == 1
    addon.slash("")
    assert addon.ns.kit.errorCount == 1
    assert addon.run("return NoDotsCustomOptions == nil or not NoDotsCustomOptions:IsShown()")
