-- SPDX-License-Identifier: GPL-3.0-or-later
-- The options window: one tickbox per micro button, ticked = its dot is hidden. Built on first open with the kit's
-- window and tickboxes; if building fails, the error is recorded once and no half-built window is ever shown.
local ADDON, ns = ...
local kit = ns.kit

local PAD, CAPTION_Y, ROWS_Y, PITCH, W = 16, 34, 50, 30, 260
local win, broken

local function sound(key)
    local id = SOUNDKIT and SOUNDKIT[key]
    if id and PlaySound then
        pcall(PlaySound, id)
    end
end

local function build()
    local UI = kit.UI
    local buttons = ns.Buttons()
    local w = kit.NewWindow({
        name = "NoDotsCustomOptions",
        title = kit.title,
        width = W,
        height = ROWS_Y + math.max(#buttons, 1) * PITCH + 12,
        posKey = "optionsPos",
    })
    local ok, err = pcall(function()
        local caption = w:CreateFontString(nil, "ARTWORK", "GameFontNormal")
        caption:SetPoint("TOPLEFT", w, "TOPLEFT", PAD, -CAPTION_Y)
        caption:SetText(ns.overridden and "NoDots is on and hides every dot." or "Hide the dot on:")
        local stack = UI.Stack(w, PAD - 6, ROWS_Y, PITCH)
        for _, entry in ipairs(buttons) do
            local name = entry[1]
            stack:Add(UI.Checkbox(w, {
                label = entry[2],
                rowWidth = W - 2 * PAD,
                get = function()
                    return ns.IsHidden(name)
                end,
                set = function(on)
                    ns.SetHidden(name, on)
                end,
            }))
        end
        w:HookScript("OnShow", function()
            stack:Refresh()
            sound("IG_CHARACTER_INFO_TAB")
        end)
        w:HookScript("OnHide", function()
            sound("IG_CHARACTER_INFO_TAB")
        end)
    end)
    if not ok then
        w:Hide()
        error(err, 0)
    end
    return w
end

function ns.ToggleOptions()
    if broken then
        return
    end
    if not win then
        broken = true -- stays set if build() throws: one recorded error, no retry with a half-built frame
        win = build()
        broken = false
    end
    win:SetShown(not win:IsShown())
end
