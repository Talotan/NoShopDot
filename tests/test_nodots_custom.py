# SPDX-License-Identifier: GPL-3.0-or-later
# pyright: reportAttributeAccessIssue=false, reportCallIssue=false, reportArgumentType=false
# Loads NoDots-Custom in .toc order in real Lua 5.1 over a small stub of the client: dots hidden by default, the
# window's tickboxes hide/show single dots and persist, nothing else touched. Run:
#   uv run --no-project --with lupa --with pytest pytest -q tests
from pathlib import Path

from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).parent.parent
FILES = [
    line.strip()
    for line in (ROOT / "NoDots-Custom.toc").read_text(encoding="utf-8").splitlines()
    if line.strip().endswith(".lua")
]

STUB = r"""
PRINTS = {}
function print(s) PRINTS[#PRINTS + 1] = s end
SlashCmdList = {}
UISpecialFrames = {}
tinsert = table.insert
SOUNDKIT = { IG_MAINMENU_OPTION_CHECKBOX_ON = 1, IG_MAINMENU_OPTION_CHECKBOX_OFF = 2, IG_CHARACTER_INFO_TAB = 3 }
SOUNDS = {}
function PlaySound(id) SOUNDS[#SOUNDS + 1] = id end

-- Widgets: real scripts, shown and checked state; any other method is a no-op.
FRAMES = {}
local Widget = {}
Widget.__index = function(_, k) return rawget(Widget, k) or function() end end
function Widget:SetScript(k, fn) self.scripts[k] = fn end
function Widget:GetScript(k) return self.scripts[k] end
function Widget:RegisterEvent(e) self.events[e] = true end
function Widget:UnregisterEvent(e) self.events[e] = nil end
function Widget:Show() local was = self.shown self.shown = true if not was and self.scripts.OnShow then self.scripts.OnShow(self) end end
function Widget:Hide() local was = self.shown self.shown = false if was and self.scripts.OnHide then self.scripts.OnHide(self) end end
function Widget:SetShown(on) if on then self:Show() else self:Hide() end end
function Widget:IsShown() return self.shown end
function Widget:SetChecked(on) self.checked = on and true or false end
function Widget:GetChecked() return self.checked end
function Widget:SetText(t) self.text = t end
function Widget:CreateFontString() return setmetatable({ scripts = {}, events = {} }, Widget) end
function Widget:CreateTexture() return setmetatable({ scripts = {}, events = {} }, Widget) end
function CreateFrame(kind, name, parent, template)
    local f = setmetatable({ kind = kind, template = template, scripts = {}, events = {}, shown = true }, Widget)
    if template == "ButtonFrameTemplate" then f.CloseButton = CreateFrame("Button", nil, f) end
    if name then _G[name] = f end
    FRAMES[#FRAMES + 1] = f
    return f
end
UIParent = CreateFrame("Frame")

local function overlay()
    local o = { a = 1, shown = true }
    function o:SetAlpha(a) self.a = a end
    function o:IsShown() return self.shown end
    return o
end
local function button(name) return { NotificationOverlay = overlay(), GetName = function() return name end } end
CharacterMicroButton = button("CharacterMicroButton")
EJMicroButton = button("EJMicroButton")
MainMenuMicroButton = button("MainMenuMicroButton")
StoreMicroButton = {}                                  -- a button without an overlay: no row, no error
UnlistedMicroButton = button("UnlistedMicroButton")    -- only reachable through MicroMenu's children
MicroMenu = { GetChildren = function() return CharacterMicroButton, UnlistedMicroButton, 42 end }

function login()
    for _, f in ipairs(FRAMES) do
        if f.events.PLAYER_LOGIN then f.scripts.OnEvent(f, "PLAYER_LOGIN") end
    end
end
function alphas()
    return CharacterMicroButton.NotificationOverlay.a, EJMicroButton.NotificationOverlay.a,
        MainMenuMicroButton.NotificationOverlay.a, UnlistedMicroButton.NotificationOverlay.a
end
function boxes()
    local t = {}
    for _, f in ipairs(FRAMES) do if f.kind == "CheckButton" then t[#t + 1] = f end end
    return t
end
"""

GLOBALS = "(function() local t = {} for k in pairs(_G) do t[#t+1] = k end return t end)()"


def boot(saved=None):
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(STUB)
    if saved is not None:
        lua.execute(saved)
    before = set(lua.eval(GLOBALS).values())
    ns = lua.table()
    for name in FILES:
        lua.eval("loadstring")((ROOT / name).read_text(encoding="utf-8"), name)("NoDots-Custom", ns)
    return lua, before


def alphas(lua):
    return list(lua.execute("return alphas()"))


def test_all_dots_hidden_by_default_quietly():
    lua, before = boot()
    lua.eval("login")()
    assert alphas(lua) == [0, 0, 0, 0]
    assert lua.eval("EJMicroButton.NotificationOverlay:IsShown()") is True  # Blizzard's state untouched
    assert not list(lua.eval("PRINTS").values())
    added = set(lua.eval(GLOBALS).values()) - before
    assert added == {
        "NoDotsCustomDB", "SLASH_NODOTSCUSTOM1", "SLASH_NODOTSCUSTOM2", "NoDotsCustom_OnCompartmentClick",
    }


def test_window_rows_follow_existing_buttons():
    lua, _ = boot()
    lua.eval("login")()
    lua.eval("SlashCmdList.NODOTSCUSTOM")("")
    win = lua.eval("NoDotsCustomOptions")
    assert win.shown is True and win.template == "ButtonFrameTemplate"
    assert list(lua.eval("UISpecialFrames").values()) == ["NoDotsCustomOptions"]
    boxes = list(lua.eval("boxes()").values())
    assert len(boxes) == 4  # Character, Adventure guide, Game menu, the unlisted one; not the Shop
    assert all(b.template == "SettingsCheckboxTemplate" and b.checked is True for b in boxes)
    lua.eval("SlashCmdList.NODOTSCUSTOM")("")
    assert win.shown is False


def test_untick_one_shows_only_that_dot_and_persists():
    lua, _ = boot()
    lua.eval("login")()
    lua.eval("NoDotsCustom_OnCompartmentClick")()
    boxes = list(lua.eval("boxes()").values())  # menu order: Character, Adventure guide, Game menu, unlisted
    ej = boxes[1]
    ej.checked = False
    ej.scripts.OnClick(ej)
    assert alphas(lua) == [0, 1, 0, 0]
    assert lua.eval("NoDotsCustomDB.hide.EJMicroButton") is False
    assert lua.eval("SOUNDS[#SOUNDS]") == 2
    ej.checked = True
    ej.scripts.OnClick(ej)
    assert alphas(lua) == [0, 0, 0, 0]
    assert lua.eval("NoDotsCustomDB.hide.EJMicroButton") is None


def test_saved_choice_applies_at_login_and_ticks_match():
    lua, _ = boot("NoDotsCustomDB = { hide = { MainMenuMicroButton = false } }")
    lua.eval("login")()
    assert alphas(lua) == [0, 0, 1, 0]
    lua.eval("SlashCmdList.NODOTSCUSTOM")("")
    assert [b.checked for b in lua.eval("boxes()").values()] == [True, True, False, True]


def test_close_button_hides_without_hideuipanel():
    lua, _ = boot()
    lua.eval("login")()
    lua.eval("SlashCmdList.NODOTSCUSTOM")("")
    win = lua.eval("NoDotsCustomOptions")
    win.CloseButton.scripts.OnClick(win.CloseButton)
    assert win.shown is False


def test_no_onupdate_and_login_unregistered():
    lua, _ = boot()
    lua.eval("login")()
    lua.eval("SlashCmdList.NODOTSCUSTOM")("")
    for f in lua.eval("FRAMES").values():
        assert f.scripts.OnUpdate is None
        assert not list(f.events.keys())
