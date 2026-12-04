# SPDX-License-Identifier: GPL-3.0-or-later
"""SavedVariables: the 1.0.0 save (hide[name] = false meant "show this dot") upgrades to schema 2."""

from helpers import alpha
from kitharness import standard

# What 1.0.0 wrote after the player unticked Guild and the Adventure guide (no schema key then).
SAVE_1_0_0 = {"hide": {"GuildMicroButton": False, "EJMicroButton": False}}


def test_upgrade_from_1_0_0(addon):
    db = standard.sv_upgrade(addon, SAVE_1_0_0)
    assert db["schema"] == 2
    assert db["shown"] == {"GuildMicroButton": True, "EJMicroButton": True}
    assert "hide" not in db
    assert alpha(addon, "GuildMicroButton") == 1 and alpha(addon, "EJMicroButton") == 1
    assert alpha(addon, "CharacterMicroButton") == 0
    assert addon.errors == []


def test_fresh_save(addon):
    db = standard.sv_upgrade(addon, {})
    assert db["schema"] == 2 and db["shown"] == {}
