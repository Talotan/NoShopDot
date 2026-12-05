# SPDX-License-Identifier: GPL-3.0-or-later
"""Which dots NoShopDot hides, and that it never writes to a dot the player leaves alone."""

from helpers import DOTS, SPY, alpha, alphas, writes


def test_only_the_shop_dot_is_hidden_by_default(addon):
    addon.run(SPY)
    addon.login()
    assert dict(zip(DOTS, alphas(addon))) == {name: (0 if name == "StoreMicroButton" else 1) for name in DOTS}
    assert sum(writes(addon, n) for n in DOTS if n != "StoreMicroButton") == 0
    assert addon.chat == [] and addon.errors == []


def test_unticked_dot_is_never_written(addon):
    addon.run(SPY)
    addon.run("StoreMicroButton.NotificationOverlay:SetAlpha(0.5); WRITES = {}")  # another addon's choice
    addon.login({"NoShopDotDB": {"schema": 1, "hide": {"StoreMicroButton": False, "GuildMicroButton": True}}})
    assert writes(addon, "StoreMicroButton") == 0
    assert alpha(addon, "StoreMicroButton") == 0.5
    assert alpha(addon, "GuildMicroButton") == 0


def test_ticking_hides_and_unticking_restores_what_we_changed_once(addon):
    addon.run(SPY)
    addon.run("CharacterMicroButton.NotificationOverlay:SetAlpha(0.7); WRITES = {}")
    addon.login()
    assert alpha(addon, "CharacterMicroButton") == 0.7
    addon.ns.SetHidden("CharacterMicroButton", True)
    assert alpha(addon, "CharacterMicroButton") == 0
    addon.ns.Apply()
    addon.ns.SetHidden("StoreMicroButton", True)  # already hidden: no rewrite
    assert writes(addon, "CharacterMicroButton") == 1
    assert writes(addon, "StoreMicroButton") == 1
    addon.ns.SetHidden("CharacterMicroButton", False)
    assert alpha(addon, "CharacterMicroButton") == 0.7
    assert writes(addon, "CharacterMicroButton") == 2


def test_nodots_enabled_means_one_notice_and_nothing_else(addon):
    addon.run(SPY)
    addon.run("STUB.addons.NoDots = { headers = {}, loaded = true }; WRITES = {}")
    addon.login()
    assert len(addon.chat) == 1 and "NoDots is also enabled" in addon.chat[0]
    assert alphas(addon) == [1] * len(DOTS)
    addon.ns.SetHidden("GuildMicroButton", True)
    addon.ns.SetHidden("StoreMicroButton", False)
    assert sum(writes(addon, n) for n in DOTS) == 0
    assert "NoDots is enabled" in "\n".join(addon.list(addon.ns.kit.StatusLines()))
    assert addon.errors == []


def test_buttons_forever_never_shows_are_left_alone(addon):
    addon.run(SPY.replace('"ProbeExtraMicroButton"', '"ProbeExtraMicroButton", "EJMicroButton"'))
    addon.login({"NoShopDotDB": {"schema": 1, "hide": {"StoreMicroButton": True, "EJMicroButton": True}}})
    assert "EJMicroButton" not in [addon.list(e)[0] for e in addon.list(addon.ns.Buttons())]
    assert writes(addon, "EJMicroButton") == 0
    assert alpha(addon, "EJMicroButton") == 1
