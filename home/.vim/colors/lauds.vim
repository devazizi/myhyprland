" Vim color file
" Theme: Lauds (Paper-light aesthetic based on Flexoki / Vesper Light)
" Source: https://github.com/ntk148v/lauds

set background=light
highlight clear

if exists("syntax_on")
  syntax reset
endif

let g:colors_name = "lauds"

" Terminal ANSI colors (16-color map from pywal/lauds)
let g:terminal_ansi_colors = [
    \ '#101010', '#C1503F', '#147A65', '#B45A20',
    \ '#7264A8', '#B34A72', '#147A65', '#F7F3E8',
    \ '#5F6166', '#C1503F', '#147A65', '#B45A20',
    \ '#7264A8', '#B34A72', '#147A65', '#FFFCF0'
    \ ]
let g:terminal_color_0  = '#101010'
let g:terminal_color_1  = '#C1503F'
let g:terminal_color_2  = '#147A65'
let g:terminal_color_3  = '#B45A20'
let g:terminal_color_4  = '#7264A8'
let g:terminal_color_5  = '#B34A72'
let g:terminal_color_6  = '#147A65'
let g:terminal_color_7  = '#F7F3E8'
let g:terminal_color_8  = '#5F6166'
let g:terminal_color_9  = '#C1503F'
let g:terminal_color_10 = '#147A65'
let g:terminal_color_11 = '#B45A20'
let g:terminal_color_12 = '#7264A8'
let g:terminal_color_13 = '#B34A72'
let g:terminal_color_14 = '#147A65'
let g:terminal_color_15 = '#FFFCF0'

" --- Editor UI ---
highlight! Normal          guifg=#101010 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! NormalNC        guifg=#101010 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! NormalFloat      guifg=#101010 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! FloatBorder     guifg=#D6D0C4 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! FloatTitle      guifg=#B45A20 guibg=#F7F3E8 gui=bold cterm=bold
highlight! ColorColumn     guifg=NONE    guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! Conceal         guifg=#6E7075 guibg=NONE    gui=NONE cterm=NONE
highlight! Cursor          guifg=#FFFCF0 guibg=#B45A20 gui=NONE cterm=NONE
highlight! CursorColumn    guifg=NONE    guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! CursorLine      guifg=NONE    guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! CursorLineNr    guifg=#B45A20 guibg=#F7F3E8 gui=bold cterm=bold
highlight! Directory       guifg=#B45A20 guibg=NONE    gui=NONE cterm=NONE
highlight! EndOfBuffer     guifg=#EDE8DC guibg=NONE    gui=NONE cterm=NONE
highlight! ErrorMsg        guifg=#C1503F guibg=NONE    gui=NONE cterm=NONE
highlight! FoldColumn      guifg=#6E7075 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! Folded          guifg=#5F6166 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! IncSearch       guifg=#FFFCF0 guibg=#B45A20 gui=NONE cterm=NONE
highlight! LineNr          guifg=#6E7075 guibg=NONE    gui=NONE cterm=NONE
highlight! MatchParen      guifg=#B45A20 guibg=#EDE8DC gui=bold cterm=bold
highlight! ModeMsg         guifg=#5F6166 guibg=NONE    gui=NONE cterm=NONE
highlight! MoreMsg         guifg=#147A65 guibg=NONE    gui=NONE cterm=NONE
highlight! NonText         guifg=#6E7075 guibg=NONE    gui=NONE cterm=NONE
highlight! Pmenu           guifg=#101010 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! PmenuSbar       guifg=NONE    guibg=#EDE8DC gui=NONE cterm=NONE
highlight! PmenuSel        guifg=#B45A20 guibg=#EDE8DC gui=NONE cterm=NONE
highlight! PmenuThumb      guifg=NONE    guibg=#D6D0C4 gui=NONE cterm=NONE
highlight! Question        guifg=#147A65 guibg=NONE    gui=NONE cterm=NONE
highlight! QuickFixLine    guifg=NONE    guibg=#F7F3E8 gui=bold cterm=bold
highlight! Search          guifg=#101010 guibg=#F3D2B8 gui=NONE cterm=NONE
highlight! SignColumn      guifg=#6E7075 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! SpecialKey      guifg=#6E7075 guibg=NONE    gui=NONE cterm=NONE
highlight! SpellBad        guisp=#C1503F gui=undercurl cterm=underline
highlight! SpellCap        guisp=#B45A20 gui=undercurl cterm=underline
highlight! SpellLocal      guisp=#147A65 gui=undercurl cterm=underline
highlight! SpellRare       guisp=#B34A72 gui=undercurl cterm=underline
highlight! StatusLine      guifg=#5F6166 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! StatusLineNC    guifg=#6E7075 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! Substitute      guifg=#FFFCF0 guibg=#147A65 gui=NONE cterm=NONE
highlight! TabLine         guifg=#5F6166 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! TabLineFill     guifg=#6E7075 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! TabLineSel      guifg=#B45A20 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! Title           guifg=#B45A20 guibg=NONE    gui=bold cterm=bold
highlight! VertSplit       guifg=#D6D0C4 guibg=NONE    gui=NONE cterm=NONE
highlight! Visual          guifg=NONE    guibg=#F3D2B8 gui=NONE cterm=NONE
highlight! WarningMsg      guifg=#B45A20 guibg=NONE    gui=NONE cterm=NONE
highlight! Whitespace      guifg=#D6D0C4 guibg=NONE    gui=NONE cterm=NONE
highlight! WildMenu        guifg=#B45A20 guibg=#EDE8DC gui=NONE cterm=NONE
highlight! WinSeparator    guifg=#D6D0C4 guibg=NONE    gui=NONE cterm=NONE

" --- Syntax Highlighting ---
highlight! Comment         guifg=#6E7075 guibg=NONE    gui=italic cterm=italic
highlight! Constant        guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! String          guifg=#147A65 guibg=NONE    gui=NONE   cterm=NONE
highlight! Character       guifg=#147A65 guibg=NONE    gui=NONE   cterm=NONE
highlight! Number          guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Boolean         guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Float           guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Identifier      guifg=#101010 guibg=NONE    gui=NONE   cterm=NONE
highlight! Function        guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Statement       guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Conditional     guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Repeat          guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Label           guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Operator        guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Keyword         guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Exception       guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! PreProc         guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Include         guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Define          guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Macro           guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! PreCondit       guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Type            guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! StorageClass    guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! Structure       guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Typedef         guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Special         guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! SpecialChar     guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Tag             guifg=#B45A20 guibg=NONE    gui=NONE   cterm=NONE
highlight! Delimiter       guifg=#5F6166 guibg=NONE    gui=NONE   cterm=NONE
highlight! SpecialComment  guifg=#6E7075 guibg=NONE    gui=italic cterm=italic
highlight! Debug           guifg=#C1503F guibg=NONE    gui=NONE   cterm=NONE
highlight! Underlined      guifg=#B45A20 guibg=NONE    gui=underline cterm=underline
highlight! Ignore          guifg=#6E7075 guibg=NONE    gui=NONE   cterm=NONE
highlight! Error           guifg=#C1503F guibg=NONE    gui=NONE   cterm=NONE
highlight! Todo            guifg=#B45A20 guibg=#F3D2B8 gui=bold   cterm=bold

" --- Diagnostics ---
highlight! DiagnosticError              guifg=#C1503F guibg=NONE    gui=NONE cterm=NONE
highlight! DiagnosticWarn               guifg=#B45A20 guibg=NONE    gui=NONE cterm=NONE
highlight! DiagnosticInfo               guifg=#147A65 guibg=NONE    gui=NONE cterm=NONE
highlight! DiagnosticHint               guifg=#5F6166 guibg=NONE    gui=NONE cterm=NONE
highlight! DiagnosticOk                 guifg=#147A65 guibg=NONE    gui=NONE cterm=NONE
highlight! DiagnosticUnderlineError     guisp=#C1503F gui=undercurl cterm=underline
highlight! DiagnosticUnderlineWarn      guisp=#B45A20 gui=undercurl cterm=underline
highlight! DiagnosticUnderlineInfo      guisp=#147A65 gui=undercurl cterm=underline
highlight! DiagnosticUnderlineHint      guisp=#5F6166 gui=undercurl cterm=underline
highlight! DiagnosticVirtualTextError   guifg=#101010 guibg=#F6C8BF gui=NONE cterm=NONE
highlight! DiagnosticVirtualTextWarn    guifg=#101010 guibg=#F3D2B8 gui=NONE cterm=NONE
highlight! DiagnosticVirtualTextInfo    guifg=#101010 guibg=#BFE9DE gui=NONE cterm=NONE
highlight! DiagnosticVirtualTextHint    guifg=#5F6166 guibg=#F7F3E8 gui=NONE cterm=NONE

" --- Diff & Git ---
highlight! DiffAdd         guifg=#147A65 guibg=#BFE9DE gui=NONE cterm=NONE
highlight! DiffChange      guifg=#5F6166 guibg=#F7F3E8 gui=NONE cterm=NONE
highlight! DiffDelete      guifg=#C1503F guibg=#F6C8BF gui=NONE cterm=NONE
highlight! DiffText        guifg=#B45A20 guibg=#F3D2B8 gui=NONE cterm=NONE
highlight! Added           guifg=#147A65 guibg=NONE    gui=NONE cterm=NONE
highlight! Changed         guifg=#5F6166 guibg=NONE    gui=NONE cterm=NONE
highlight! Removed         guifg=#C1503F guibg=NONE    gui=NONE cterm=NONE

" --- Git Plugins (vim-gitgutter / gitsigns) ---
highlight! GitGutterAdd          guifg=#147A65 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! GitGutterChange       guifg=#B45A20 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! GitGutterDelete       guifg=#C1503F guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! GitGutterChangeDelete guifg=#B45A20 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! GitSignsAdd           guifg=#147A65 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! GitSignsChange        guifg=#B45A20 guibg=#FFFCF0 gui=NONE cterm=NONE
highlight! GitSignsDelete        guifg=#C1503F guibg=#FFFCF0 gui=NONE cterm=NONE

" --- FileType Syntax Enhancements ---
highlight! markdownHeadingDelimiter guifg=#B45A20 gui=bold
highlight! markdownH1               guifg=#B45A20 gui=bold
highlight! markdownH2               guifg=#B45A20 gui=bold
highlight! markdownH3               guifg=#B45A20 gui=bold
highlight! markdownH4               guifg=#B45A20 gui=bold
highlight! markdownH5               guifg=#B45A20 gui=bold
highlight! markdownH6               guifg=#B45A20 gui=bold
highlight! markdownCode             guifg=#147A65 guibg=#F7F3E8
highlight! markdownCodeBlock        guifg=#101010 guibg=#F7F3E8
highlight! markdownLinkText         guifg=#B45A20 gui=underline
highlight! markdownUrl              guifg=#5F6166 gui=underline

highlight! htmlTag                  guifg=#5F6166
highlight! htmlEndTag               guifg=#5F6166
highlight! htmlTagName              guifg=#B45A20
highlight! htmlArg                  guifg=#B45A20
highlight! xmlTag                   guifg=#5F6166
highlight! xmlEndTag                guifg=#5F6166
highlight! xmlTagName               guifg=#B45A20

highlight! pythonBuiltin            guifg=#B45A20
highlight! pythonFunction           guifg=#B45A20
highlight! pythonDecorator          guifg=#B45A20
highlight! yamlKey                  guifg=#B45A20
highlight! yamlBlockMappingKey      guifg=#B45A20
highlight! jsonKeyword              guifg=#B45A20
highlight! jsonString               guifg=#147A65

" --- StatusLine Modes (Custom Statusline in .vimrc) ---
highlight! StatusNormal  guifg=#FFFCF0 guibg=#B45A20 gui=bold
highlight! StatusInsert  guifg=#FFFCF0 guibg=#147A65 gui=bold
highlight! StatusVisual  guifg=#FFFCF0 guibg=#5F6166 gui=bold
highlight! StatusReplace guifg=#FFFCF0 guibg=#C1503F gui=bold
highlight! StatusText    guifg=#5F6166 guibg=#EDE8DC
highlight! StatusMeta    guifg=#B45A20 guibg=#F7F3E8

" --- Neovim Treesitter & Extended Integrations ---
if has("nvim")
  highlight! @variable guifg=#101010 gui=NONE cterm=NONE
  highlight! @variable.builtin guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @variable.parameter guifg=#101010 gui=NONE cterm=NONE
  highlight! @variable.member guifg=#101010 gui=NONE cterm=NONE
  highlight! @constant guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @constant.builtin guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @constant.macro guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @module guifg=#101010 gui=NONE cterm=NONE
  highlight! @label guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @string guifg=#147A65 gui=NONE cterm=NONE
  highlight! @string.documentation guifg=#147A65 gui=NONE cterm=NONE
  highlight! @string.regexp guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @string.escape guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @character guifg=#147A65 gui=NONE cterm=NONE
  highlight! @number guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @boolean guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @float guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @function guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @function.builtin guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @function.call guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @function.macro guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @method guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @method.call guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @constructor guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @keyword guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @keyword.function guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @keyword.operator guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @keyword.return guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @conditional guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @repeat guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @operator guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @type guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @type.builtin guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @property guifg=#101010 gui=NONE cterm=NONE
  highlight! @field guifg=#101010 gui=NONE cterm=NONE
  highlight! @punctuation.delimiter guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @punctuation.bracket guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @punctuation.special guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @comment guifg=#6E7075 gui=italic cterm=italic
  highlight! @comment.documentation guifg=#6E7075 gui=italic cterm=italic
  highlight! @error guifg=#C1503F gui=NONE cterm=NONE
  highlight! @tag guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @tag.attribute guifg=#B45A20 gui=NONE cterm=NONE
  highlight! @tag.delimiter guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @markup.heading guifg=#B45A20 gui=bold cterm=bold
  highlight! @markup.strong guifg=#101010 gui=bold cterm=bold
  highlight! @markup.italic guifg=#101010 gui=italic cterm=italic
  highlight! @markup.link guifg=#B45A20 gui=underline cterm=underline
  highlight! @markup.link.url guifg=#5F6166 gui=underline cterm=underline
  highlight! @markup.raw guifg=#5F6166 gui=NONE cterm=NONE
  highlight! @diff.plus guifg=#147A65 gui=NONE cterm=NONE
  highlight! @diff.minus guifg=#C1503F gui=NONE cterm=NONE
  highlight! @diff.delta guifg=#B45A20 gui=NONE cterm=NONE
  highlight! TelescopeNormal guifg=#101010 guibg=#F7F3E8 gui=NONE cterm=NONE
  highlight! TelescopeBorder guifg=#D6D0C4 guibg=#F7F3E8 gui=NONE cterm=NONE
  highlight! TelescopePromptNormal guifg=#101010 guibg=#EDE8DC gui=NONE cterm=NONE
  highlight! TelescopePromptBorder guifg=#D6D0C4 guibg=#EDE8DC gui=NONE cterm=NONE
  highlight! TelescopePromptTitle guifg=#FFFCF0 guibg=#B45A20 gui=NONE cterm=NONE
  highlight! TelescopePreviewTitle guifg=#FFFCF0 guibg=#147A65 gui=NONE cterm=NONE
  highlight! TelescopeResultsTitle guifg=#FFFCF0 guibg=#5F6166 gui=NONE cterm=NONE
  highlight! TelescopeSelection guifg=#B45A20 guibg=#EDE8DC gui=NONE cterm=NONE
  highlight! TelescopeMatching guifg=#B45A20 gui=bold cterm=bold
endif
