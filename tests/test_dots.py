# SPDX-License-Identifier: GPL-3.0-or-later
"""Which dots NoDots-Custom hides, and that it never writes to a dot the player leaves alone."""

from helpers import SPY, alpha, alphas, writes


def test_every_dot_hidden_by_default(addon):
    addon.login()
    assert alphas(addon) == [0, 0, 0, 0, 0]
    assert addon.chat == [] and addon.errors == []


def test_unticked_dot_is_never_written(addon):
    addon.run(SPY)
    addon.run("EJMicroButton.NotificationOverlay:SetAlpha(0.5); WRITES = {}")  # another addon's choice
    addon.login({"NoDotsCustomDB": {"schema": 2, "shown": {"EJMicroButton": True}}})
    assert writes(addon, "EJMicroButton") == 0
    assert alpha(addon, "EJMicroButton") == 0.5
    assert alpha(addon, "GuildMicroButton") == 0


def test_unticking_restores_what_we_changed_once(addon):
    addon.run(SPY)
    addon.run("CharacterMicroButton.NotificationOverlay:SetAlpha(0.7); WRITES = {}")
    addon.login()
    assert alpha(addon, "CharacterMicroButton") == 0
    addon.ns.SetHidden("CharacterMicroButton", False)
    assert alpha(addon, "CharacterMicroButton") == 0.7
    addon.ns.Apply()
    addon.ns.SetHidden("GuildMicroButton", True)  # already hidden: no rewrite
    assert writes(addon, "CharacterMicroButton") == 2
    assert writes(addon, "GuildMicroButton") == 1
    addon.ns.SetHidden("CharacterMicroButton", True)
    assert alpha(addon, "CharacterMicroButton") == 0


def test_nodots_enabled_means_one_notice_and_nothing_else(addon):
    addon.run(SPY)
    addon.run('STUB.addons.NoDots = { headers = {}, loaded = true }; WRITES = {}')
    addon.login()
    assert len(addon.chat) == 1 and "NoDots is also enabled" in addon.chat[0]
    assert alphas(addon) == [1, 1, 1, 1, 1]
    addon.ns.SetHidden("EJMicroButton", False)
    addon.ns.SetHidden("EJMicroButton", True)
    assert sum(writes(addon, n) for n in ("EJMicroButton", "GuildMicroButton")) == 0
    assert "NoDots is enabled" in "\n".join(addon.list(addon.ns.kit.StatusLines()))
    assert addon.errors == []
