-- SPDX-License-Identifier: GPL-3.0-or-later
-- The options page in the game's Settings (Esc > Options > AddOns > NoShopDot): one tickbox per micro button,
-- ticked = its dot is hidden. The page is registered at load; its rows are built the first time the panel shows it
-- (the buttons and the NoDots check are known by then). A failed build records one error and leaves the page empty.
local ADDON, ns = ...
local kit = ns.kit

local PAD, WIDTH, ROWS_Y, PITCH = 16, 600, 120, 30
local page, stack, caption, built

local function buildRows()
    local UI = kit.UI
    local rows = UI.Stack(page, PAD - 6, ROWS_Y, PITCH)
    for _, entry in ipairs(ns.Buttons()) do
        local name = entry[1]
        rows:Add(UI.Checkbox(page, {
            label = entry[2],
            rowWidth = WIDTH / 2,
            get = function()
                return ns.IsHidden(name)
            end,
            set = function(on)
                ns.SetHidden(name, on)
            end,
        }))
    end
    stack = rows
end

local function onShow()
    if not built then
        built = true -- set before building: a throw records one error and is never retried with half the rows
        buildRows()
    end
    caption:SetText(ns.overridden and "NoDots is on and hides every dot." or "Hide the dot on:")
    if stack then
        stack:Refresh()
    end
end

local function build()
    local UI = kit.UI
    page = CreateFrame("Frame", nil, UIParent)
    ns.page = page -- for the tests
    page:Hide() -- the Settings panel shows it

    local title = UI.Heading(page, kit.title)
    pcall(title.SetFontObject, title, "GameFontHighlightHuge")
    title:SetPoint("TOPLEFT", page, "TOPLEFT", PAD, -PAD)

    local note = UI.Note(
        page,
        "Hides the blue notification dot on the micro menu's Shop button. Tick any other button to hide its dot too.",
        WIDTH - 2 * PAD
    )
    note:SetPoint("TOPLEFT", title, "BOTTOMLEFT", 0, -10)

    caption = page:CreateFontString(nil, "ARTWORK", "GameFontNormal")
    caption:SetPoint("TOPLEFT", note, "BOTTOMLEFT", 0, -16)

    page:HookScript("OnShow", kit.Safe("options page", onShow))
    UI.RegisterSettings(page, kit.title)
end

kit.OnLoad(function()
    kit.Call("options page", build)
end)
