std = "lua51"
max_line_length = 120
unused_args = false
exclude_files = { "tests/" }

globals = {
    "NoDotsCustomDB", "SLASH_NODOTSCUSTOM1", "SLASH_NODOTSCUSTOM2", "SlashCmdList.NODOTSCUSTOM",
    "NoDotsCustom_OnCompartmentClick",
}

read_globals = {
    "CreateFrame", "SlashCmdList", "issecretvalue", "SOUNDKIT", "PlaySound", "C_Texture", "UIParent",
    "UISpecialFrames", "tinsert", "ButtonFrameTemplate_HidePortrait", "ButtonFrameTemplate_HideButtonBar",
}
