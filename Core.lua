-- SPDX-License-Identifier: GPL-3.0-or-later
-- NoDots-Custom: NoDots with a per-button choice of which micro menu dots to hide.
--
-- Same mechanism as NoDots: each micro button's dot is its NotificationOverlay frame, which Blizzard only shows or
-- hides. Zeroing its alpha hides the dot without changing Blizzard's logic; nothing is hooked and no field is written
-- onto a Blizzard frame. Runs once at login and again only when a tickbox changes. No OnUpdate, no events after login.
local ADDON, ns = ...

-- Forever's micro buttons in menu order, with their labels for the options window. Named lookups cover a UI addon
-- that reparents the buttons; MicroMenu's children cover any button not listed here.
ns.BUTTONS = {
    { "CharacterMicroButton", "Character" },
    { "ProfessionMicroButton", "Professions" },
    { "PlayerSpellsMicroButton", "Talents and spellbook" },
    { "SpellbookMicroButton", "Spellbook" },
    { "TalentMicroButton", "Talents" },
    { "AchievementMicroButton", "Achievements" },
    { "QuestLogMicroButton", "Quest log" },
    { "HousingMicroButton", "Housing" },
    { "GuildMicroButton", "Guild" },
    { "SocialsMicroButton", "Social" },
    { "LFDMicroButton", "Group finder" },
    { "PVPMicroButton", "Player vs. player" },
    { "CollectionsMicroButton", "Collections" },
    { "EJMicroButton", "Adventure guide" },
    { "LegacyMicroButton", "Legacy" },
    { "StoreMicroButton", "Shop" },
    { "MainMenuMicroButton", "Game menu" },
    { "HelpMicroButton", "Help" },
}

local function overlayOf(button)
    local overlay = type(button) == "table" and button.NotificationOverlay
    if type(overlay) == "table" and overlay.SetAlpha then
        return overlay
    end
end

local function nameOf(frame)
    if type(frame) == "table" and frame.GetName then
        local ok, name = pcall(frame.GetName, frame)
        if ok and type(name) == "string" and not (issecretvalue and issecretvalue(name)) then
            return name
        end
    end
end

-- The buttons that exist and have a dot, as a list of { name, label, button }, menu order first.
function ns.Buttons()
    local list, seen = {}, {}
    for _, entry in ipairs(ns.BUTTONS) do
        local button = _G[entry[1]]
        if overlayOf(button) then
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
                if name and not seen[child] and overlayOf(child) then
                    list[#list + 1] = { name, (name:gsub("MicroButton$", "")), child }
                    seen[child] = true
                end
            end
        end
    end
    return list
end

-- Every dot is hidden unless the player unticked it (saved as false), so new buttons start hidden too.
function ns.IsHidden(name)
    return NoDotsCustomDB.hide[name] ~= false
end

function ns.SetHidden(name, hide)
    if hide then
        NoDotsCustomDB.hide[name] = nil
    else
        NoDotsCustomDB.hide[name] = false
    end
    ns.Apply()
end

function ns.Apply()
    for _, entry in ipairs(ns.Buttons()) do
        pcall(entry[3].NotificationOverlay.SetAlpha, entry[3].NotificationOverlay, ns.IsHidden(entry[1]) and 0 or 1)
    end
end

local loader = CreateFrame("Frame")
loader:RegisterEvent("PLAYER_LOGIN")
loader:SetScript("OnEvent", function(self)
    self:UnregisterEvent("PLAYER_LOGIN")
    if type(NoDotsCustomDB) ~= "table" then
        NoDotsCustomDB = {}
    end
    if type(NoDotsCustomDB.hide) ~= "table" then
        NoDotsCustomDB.hide = {}
    end
    ns.ready = true
    pcall(ns.Apply)
end)

local function open()
    if not ns.ready then
        return
    end
    local ok, err = pcall(ns.ToggleOptions)
    if not ok and not ns.warned then
        ns.warned = true
        print("|cffffd100" .. ADDON .. "|r: options failed to open: " .. tostring(err))
    end
end

SLASH_NODOTSCUSTOM1 = "/nodotscustom"
SLASH_NODOTSCUSTOM2 = "/ndc"
SlashCmdList.NODOTSCUSTOM = open

-- Addon compartment (## AddonCompartmentFunc; the kit takes it over when Core adopts it)
function NoDotsCustom_OnAddonCompartmentClick()
    open()
end
