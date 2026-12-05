-- SPDX-License-Identifier: GPL-3.0-or-later
-- NoShopDot: hides the blue notification dot on the Shop micro button; any other button's dot can be hidden too
-- from the options (forever-kit tier 1).
--
-- Why touching a Blizzard frame is safe here (the hiding-addon exception, forever-addon skill restrictions.md):
-- each micro button's dot is its NotificationOverlay frame (Blizzard_MicroMenu). It isn't protected, and Blizzard
-- only ever calls SetShown/IsShown on it, never SetAlpha, so zeroing its alpha hides the dot without changing
-- Blizzard's logic: HasNotification() still reads IsShown(). Nothing is hooked, hidden or re-scripted, and no field
-- is written. We write alpha only to the dots the player hides, every write is under pcall, and a dot the player
-- unticks gets back exactly the alpha it had before we touched it, once. A dot left ticked off is never written.
local ADDON, ns = ...
local kit = ns.kit

-- Forever's micro buttons in menu order, with their labels for the options window. Named lookups cover a UI addon
-- that reparents the buttons; MicroMenu's children cover any button not listed here.
ns.BUTTONS = {
    { "CharacterMicroButton", "Character" },
    { "ProfessionMicroButton", "Professions" },
    { "SpellbookMicroButton", "Spellbook" },
    { "TalentMicroButton", "Talents" },
    { "QuestLogMicroButton", "Quest log" },
    { "GuildMicroButton", "Guild" },
    { "LFDMicroButton", "Group finder" },
    { "PVPMicroButton", "Player vs. player" },
    { "CollectionsMicroButton", "Collections" },
    { "LegacyMicroButton", "Legacy" },
    { "StoreMicroButton", "Shop" },
    { "MainMenuMicroButton", "Game menu" },
    { "HelpMicroButton", "Help" },
}

-- Buttons the Mainline client creates that Forever's micro menu never shows (checked in game 2026-12-05): left out
-- everywhere, even if they turn up as MicroMenu children. NoShopDot targets Forever only.
local NOT_ON_FOREVER = {
    PlayerSpellsMicroButton = true,
    AchievementMicroButton = true,
    HousingMicroButton = true,
    EJMicroButton = true,
}

local ICON = "Interface\\AddOns\\NoShopDot\\media\\icon" -- the minimap button's bare art: LibDBIcon's ring frames it

local function overlayOf(button)
    local overlay = type(button) == "table" and button.NotificationOverlay
    if type(overlay) == "table" and overlay.SetAlpha then
        return overlay
    end
end

local function nameOf(frame)
    if type(frame) == "table" and frame.GetName then
        local ok, name = pcall(frame.GetName, frame)
        if ok and type(name) == "string" and not kit.IsSecret(name) then
            return name
        end
    end
end

-- The buttons that exist and have a dot, as a list of { name, label, button }, menu order first.
function ns.Buttons()
    local list, seen = {}, {}
    for _, entry in ipairs(ns.BUTTONS) do
        local button = _G[entry[1]]
        if overlayOf(button) and not seen[button] then
            list[#list + 1] = { entry[1], entry[2], button }
            seen[button] = true
        end
    end
    local menu = _G.MicroMenu
    if type(menu) == "table" and menu.GetChildren then
        local ok, children = pcall(function()
            return { menu:GetChildren() }
        end)
        if ok then
            for _, child in ipairs(children) do
                local name = nameOf(child)
                if name and not NOT_ON_FOREVER[name] and not seen[child] and overlayOf(child) then
                    list[#list + 1] = { name, (name:gsub("MicroButton$", "")), child }
                    seen[child] = true
                end
            end
        end
    end
    return list
end

-- db.hide[name] = true hides that button's dot. Only the Shop's starts hidden (defaults below); every other button,
-- including any a later patch adds, keeps its dot until the player ticks it. Unticking saves false, so the default
-- never comes back on its own.
function ns.IsHidden(name)
    return ns.db ~= nil and ns.db.hide[name] == true
end

function ns.SetHidden(name, hide)
    ns.db.hide[name] = hide and true or false
    ns.Apply()
end

-- overlay -> the alpha it had before we zeroed it. Only these overlays are ever written again.
local changed = {}

function ns.Apply()
    if ns.overridden or not ns.db then
        return
    end
    for _, entry in ipairs(ns.Buttons()) do
        local overlay = entry[3].NotificationOverlay
        if ns.IsHidden(entry[1]) then
            if changed[overlay] == nil then
                local ok, alpha = pcall(overlay.GetAlpha, overlay)
                changed[overlay] = kit.Num(ok and alpha, 1)
                pcall(overlay.SetAlpha, overlay, 0)
            end
        elseif changed[overlay] ~= nil then
            pcall(overlay.SetAlpha, overlay, changed[overlay])
            changed[overlay] = nil
        end
    end
end

local function hiddenCount()
    local list, n = ns.Buttons(), 0
    for _, entry in ipairs(list) do
        if ns.IsHidden(entry[1]) then
            n = n + 1
        end
    end
    return n, #list
end

local function stateLine()
    if ns.overridden then
        return "Off: NoDots is enabled and hides every dot"
    end
    return string.format("%d of %d dots hidden", hiddenCount())
end

kit.OnLoad(function()
    ns.db = kit.InitDB({
        name = "NoShopDotDB",
        schema = 1,
        -- minimap is LibDBIcon's own table. The button starts hidden (the options tickbox or `/nsd minimap on`
        -- shows it); a save from before the button existed gets the same default.
        defaults = { hide = { StoreMicroButton = true }, minimap = { hide = true } },
        keep = { "minimap" },
    })
    kit.InitSlash({
        commands = { "/nsd", "/noshopdot" },
        open = function()
            kit.UI.ToggleSettings()
        end,
    })
    kit.InitMinimap({
        icon = ICON,
        state = stateLine,
    })
    kit.AddStatus(function()
        return "Dots: " .. stateLine()
    end)
end)

-- Every addon has loaded by PLAYER_LOGIN. NoDots hides every dot; if it is on, we stand aside so the two never fight.
kit.Once("PLAYER_LOGIN", function()
    if C_AddOns and C_AddOns.IsAddOnLoaded and C_AddOns.IsAddOnLoaded("NoDots") then
        ns.overridden = true
        kit.Print("NoDots is also enabled and hides every dot, so this does nothing. Turn one off in the AddOns list.")
        return
    end
    ns.Apply()
end)
