" Vim color file
" Theme: jb (JetBrains New UI theme for Vim, faithfully ported from nickkadutskyi/jb.nvim)
" Source: https://github.com/nickkadutskyi/jb.nvim

highlight clear
if exists("syntax_on")
  syntax reset
endif

let g:colors_name = "jb"

if &background ==# 'light'
  " ==============================================================================
  " JETBRAINS LIGHT
  " ==============================================================================
  let g:terminal_ansi_colors = [
      \ '#000000', '#C93645', '#357D1F', '#B2A400',
      \ '#225CD6', '#6E32E5', '#007A80', '#BEC0C5',
      \ '#6C707E', '#FF5462', '#3DCC3D', '#D4BB00',
      \ '#009DFF', '#D659FF', '#31C4B3', '#D2D4D9'
      \ ]
  let g:terminal_color_0  = '#000000'
  let g:terminal_color_1  = '#C93645'
  let g:terminal_color_2  = '#357D1F'
  let g:terminal_color_3  = '#B2A400'
  let g:terminal_color_4  = '#225CD6'
  let g:terminal_color_5  = '#6E32E5'
  let g:terminal_color_6  = '#007A80'
  let g:terminal_color_7  = '#BEC0C5'
  let g:terminal_color_8  = '#6C707E'
  let g:terminal_color_9  = '#FF5462'
  let g:terminal_color_10 = '#3DCC3D'
  let g:terminal_color_11 = '#D4BB00'
  let g:terminal_color_12 = '#009DFF'
  let g:terminal_color_13 = '#D659FF'
  let g:terminal_color_14 = '#31C4B3'
  let g:terminal_color_15 = '#D2D4D9'

  " Editor UI
  highlight! Normal          guifg=#080808 guibg=#FFFFFF gui=NONE       cterm=NONE
  highlight! NormalNC        guifg=#080808 guibg=#FFFFFF gui=NONE       cterm=NONE
  highlight! NormalFloat     guifg=#080808 guibg=#F5F8FE gui=NONE       cterm=NONE
  highlight! FloatBorder     guifg=#D5D8DF guibg=#F5F8FE gui=NONE       cterm=NONE
  highlight! FloatTitle      guifg=#080808 guibg=#F5F8FE gui=bold       cterm=bold
  highlight! Cursor          guifg=#FFFFFF guibg=#000000 gui=NONE       cterm=NONE
  highlight! CursorLine      guifg=NONE    guibg=#F5F8FE gui=NONE       cterm=NONE
  highlight! CursorColumn    guifg=NONE    guibg=#F5F8FE gui=NONE       cterm=NONE
  highlight! ColorColumn     guifg=NONE    guibg=#F5F8FE gui=NONE       cterm=NONE
  highlight! LineNr          guifg=#AEB3C2 guibg=NONE    gui=NONE       cterm=NONE
  highlight! CursorLineNr    guifg=#50535A guibg=#F5F8FE gui=bold       cterm=bold
  highlight! VertSplit       guifg=#EBECF0 guibg=NONE    gui=NONE       cterm=NONE
  highlight! WinSeparator    guifg=#EBECF0 guibg=NONE    gui=NONE       cterm=NONE
  highlight! StatusLine      guifg=#606268 guibg=#E9EAEE gui=NONE       cterm=NONE
  highlight! StatusLineNC    guifg=#8C8C8C guibg=#F5F5F7 gui=NONE       cterm=NONE
  highlight! Visual          guifg=NONE    guibg=#A6D2FF gui=NONE       cterm=NONE
  highlight! VisualNOS       guifg=NONE    guibg=#A6D2FF gui=NONE       cterm=NONE
  highlight! Search          guifg=#080808 guibg=#EDF3FF gui=NONE       cterm=NONE
  highlight! IncSearch       guifg=#080808 guibg=#A6D2FF gui=bold       cterm=bold
  highlight! CurSearch       guifg=#080808 guibg=#A6D2FF gui=underline  cterm=underline
  highlight! MatchParen      guifg=NONE    guibg=#BAC6DB gui=bold       cterm=bold
  highlight! Directory       guifg=#2470B3 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Folded          guifg=#8C8C8C guibg=#F5F8FE gui=NONE       cterm=NONE
  highlight! FoldColumn      guifg=#AEB3C2 guibg=NONE    gui=NONE       cterm=NONE
  highlight! SignColumn      guifg=#AEB3C2 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Pmenu           guifg=#080808 guibg=#FFFFFF gui=NONE       cterm=NONE
  highlight! PmenuSel        guifg=#080808 guibg=#EDF3FF gui=NONE       cterm=NONE
  highlight! PmenuSbar       guifg=NONE    guibg=#F5F5F7 gui=NONE       cterm=NONE
  highlight! PmenuThumb      guifg=NONE    guibg=#D5D8DF gui=NONE       cterm=NONE
  highlight! WildMenu        guifg=#080808 guibg=#EDF3FF gui=bold       cterm=bold
  highlight! TabLine         guifg=#515151 guibg=#FFFFFF gui=NONE       cterm=NONE
  highlight! TabLineSel      guifg=#151618 guibg=#E4EBFC gui=bold       cterm=bold
  highlight! TabLineFill     guifg=#515151 guibg=#FFFFFF gui=NONE       cterm=NONE
  highlight! ErrorMsg        guifg=#CF222E guibg=NONE    gui=bold       cterm=bold
  highlight! WarningMsg      guifg=#B2A400 guibg=NONE    gui=NONE       cterm=NONE
  highlight! MoreMsg         guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! ModeMsg         guifg=#080808 guibg=NONE    gui=bold       cterm=bold
  highlight! Question        guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! EndOfBuffer     guifg=#FFFFFF guibg=NONE    gui=NONE       cterm=NONE
  highlight! NonText         guifg=#D5D8DF guibg=NONE    gui=NONE       cterm=NONE
  highlight! Whitespace      guifg=#EBECF0 guibg=NONE    gui=NONE       cterm=NONE
  highlight! SpecialKey      guifg=#AEB3C2 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Conceal         guifg=#AEB3C2 guibg=NONE    gui=NONE       cterm=NONE

  " Syntax Highlighting
  highlight! Comment         guifg=#8C8C8C guibg=NONE    gui=italic     cterm=italic
  highlight! SpecialComment  guifg=#8C8C8C guibg=NONE    gui=italic     cterm=italic
  highlight! Constant        guifg=#871094 guibg=NONE    gui=italic     cterm=italic
  highlight! String          guifg=#067D17 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Character       guifg=#067D17 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Number          guifg=#1750EB guibg=NONE    gui=NONE       cterm=NONE
  highlight! Boolean         guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Float           guifg=#1750EB guibg=NONE    gui=NONE       cterm=NONE
  highlight! Identifier      guifg=#000000 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Function        guifg=#00627A guibg=NONE    gui=NONE       cterm=NONE
  highlight! Statement       guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Conditional     guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Repeat          guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Label           guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Operator        guifg=#080808 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Keyword         guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Exception       guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! PreProc         guifg=#9E880D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Include         guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Define          guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Macro           guifg=#9E880D guibg=NONE    gui=NONE       cterm=NONE
  highlight! PreCondit       guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Type            guifg=#0033B3 guibg=NONE    gui=NONE       cterm=NONE
  highlight! StorageClass    guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Structure       guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Typedef         guifg=#0033B3 guibg=NONE    gui=bold       cterm=bold
  highlight! Special         guifg=#0037A6 guibg=NONE    gui=NONE       cterm=NONE
  highlight! SpecialChar     guifg=#0037A6 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Tag             guifg=#0033B3 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Delimiter       guifg=#080808 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Debug           guifg=#CF222E guibg=NONE    gui=NONE       cterm=NONE
  highlight! Underlined      guifg=#0033B3 guibg=NONE    gui=underline  cterm=underline
  highlight! Ignore          guifg=#AEB3C2 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Error           guifg=#CF222E guibg=NONE    gui=undercurl  cterm=underline guisp=#CF222E
  highlight! Todo            guifg=#007A80 guibg=NONE    gui=bold,italic cterm=bold,italic

  " Diffs & VCS
  highlight! DiffAdd         guifg=NONE    guibg=#BEE6BE gui=NONE       cterm=NONE
  highlight! DiffChange      guifg=NONE    guibg=#C2D8F2 gui=NONE       cterm=NONE
  highlight! DiffDelete      guifg=NONE    guibg=#D6D6D6 gui=NONE       cterm=NONE
  highlight! DiffText        guifg=NONE    guibg=#A6D2FF gui=NONE       cterm=NONE
  highlight! diffAdded       guifg=#357D1F guibg=NONE    gui=NONE       cterm=NONE
  highlight! diffRemoved     guifg=#C93645 guibg=NONE    gui=NONE       cterm=NONE
  highlight! diffChanged     guifg=#225CD6 guibg=NONE    gui=NONE       cterm=NONE
  highlight! GitGutterAdd    guifg=#357D1F guibg=NONE    gui=NONE       cterm=NONE
  highlight! GitGutterChange guifg=#225CD6 guibg=NONE    gui=NONE       cterm=NONE
  highlight! GitGutterDelete guifg=#C93645 guibg=NONE    gui=NONE       cterm=NONE

  " Diagnostics
  highlight! DiagnosticError guifg=#CF222E guibg=NONE    gui=NONE       cterm=NONE
  highlight! DiagnosticWarn  guifg=#B2A400 guibg=NONE    gui=NONE       cterm=NONE
  highlight! DiagnosticInfo  guifg=#225CD6 guibg=NONE    gui=NONE       cterm=NONE
  highlight! DiagnosticHint  guifg=#007A80 guibg=NONE    gui=NONE       cterm=NONE

else
  " ==============================================================================
  " JETBRAINS DARK (Default)
  " ==============================================================================
  let g:terminal_ansi_colors = [
      \ '#000000', '#F27481', '#6BCC62', '#E0CE70',
      \ '#5594FA', '#C092FA', '#47CCBD', '#CED0D6',
      \ '#4E5157', '#FF6B7A', '#67FF59', '#FFEC1A',
      \ '#3399FF', '#D970FF', '#40FFE9', '#FFFFFF'
      \ ]
  let g:terminal_color_0  = '#000000'
  let g:terminal_color_1  = '#F27481'
  let g:terminal_color_2  = '#6BCC62'
  let g:terminal_color_3  = '#E0CE70'
  let g:terminal_color_4  = '#5594FA'
  let g:terminal_color_5  = '#C092FA'
  let g:terminal_color_6  = '#47CCBD'
  let g:terminal_color_7  = '#CED0D6'
  let g:terminal_color_8  = '#4E5157'
  let g:terminal_color_9  = '#FF6B7A'
  let g:terminal_color_10 = '#67FF59'
  let g:terminal_color_11 = '#FFEC1A'
  let g:terminal_color_12 = '#3399FF'
  let g:terminal_color_13 = '#D970FF'
  let g:terminal_color_14 = '#40FFE9'
  let g:terminal_color_15 = '#FFFFFF'

  " Editor UI
  highlight! Normal          guifg=#BCBEC4 guibg=#191A1C gui=NONE       cterm=NONE
  highlight! NormalNC        guifg=#BCBEC4 guibg=#191A1C gui=NONE       cterm=NONE
  highlight! NormalFloat     guifg=#BCBEC4 guibg=#26282E gui=NONE       cterm=NONE
  highlight! FloatBorder     guifg=#43454A guibg=#26282E gui=NONE       cterm=NONE
  highlight! FloatTitle      guifg=#DFE1E5 guibg=#26282E gui=bold       cterm=bold
  highlight! Cursor          guifg=#191A1C guibg=#CED0D6 gui=NONE       cterm=NONE
  highlight! CursorLine      guifg=NONE    guibg=#1F2024 gui=NONE       cterm=NONE
  highlight! CursorColumn    guifg=NONE    guibg=#1F2024 gui=NONE       cterm=NONE
  highlight! ColorColumn     guifg=NONE    guibg=#1F2024 gui=NONE       cterm=NONE
  highlight! LineNr          guifg=#4B5059 guibg=NONE    gui=NONE       cterm=NONE
  highlight! CursorLineNr    guifg=#A1A3AB guibg=#1F2024 gui=bold       cterm=bold
  highlight! VertSplit       guifg=#2B2D30 guibg=NONE    gui=NONE       cterm=NONE
  highlight! WinSeparator    guifg=#2B2D30 guibg=NONE    gui=NONE       cterm=NONE
  highlight! StatusLine      guifg=#95979C guibg=#26282C gui=NONE       cterm=NONE
  highlight! StatusLineNC    guifg=#6C707E guibg=#1E1F22 gui=NONE       cterm=NONE
  highlight! Visual          guifg=NONE    guibg=#214283 gui=NONE       cterm=NONE
  highlight! VisualNOS       guifg=NONE    guibg=#214283 gui=NONE       cterm=NONE
  highlight! Search          guifg=#BCBEC4 guibg=#1B3E2F gui=NONE       cterm=NONE
  highlight! IncSearch       guifg=#BCBEC4 guibg=#214283 gui=bold       cterm=bold
  highlight! CurSearch       guifg=#BCBEC4 guibg=#214283 gui=underline  cterm=underline
  highlight! MatchParen      guifg=NONE    guibg=#43454A gui=bold       cterm=bold
  highlight! Directory       guifg=#56A8F5 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Folded          guifg=#868A91 guibg=#1F2024 gui=NONE       cterm=NONE
  highlight! FoldColumn      guifg=#4B5059 guibg=NONE    gui=NONE       cterm=NONE
  highlight! SignColumn      guifg=#4B5059 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Pmenu           guifg=#BCBEC4 guibg=#27282B gui=NONE       cterm=NONE
  highlight! PmenuSel        guifg=#DFE1E5 guibg=#2E436E gui=NONE       cterm=NONE
  highlight! PmenuSbar       guifg=NONE    guibg=#1E1F22 gui=NONE       cterm=NONE
  highlight! PmenuThumb      guifg=NONE    guibg=#43454A gui=NONE       cterm=NONE
  highlight! WildMenu        guifg=#DFE1E5 guibg=#2E436E gui=bold       cterm=bold
  highlight! TabLine         guifg=#868A91 guibg=#1E1F22 gui=NONE       cterm=NONE
  highlight! TabLineSel      guifg=#DFE1E5 guibg=#2B2D30 gui=bold       cterm=bold
  highlight! TabLineFill     guifg=#868A91 guibg=#1E1F22 gui=NONE       cterm=NONE
  highlight! ErrorMsg        guifg=#FA6675 guibg=NONE    gui=bold       cterm=bold
  highlight! WarningMsg      guifg=#F3C863 guibg=NONE    gui=NONE       cterm=NONE
  highlight! MoreMsg         guifg=#56A8F5 guibg=NONE    gui=bold       cterm=bold
  highlight! ModeMsg         guifg=#BCBEC4 guibg=NONE    gui=bold       cterm=bold
  highlight! Question        guifg=#56A8F5 guibg=NONE    gui=bold       cterm=bold
  highlight! EndOfBuffer     guifg=#191A1C guibg=NONE    gui=NONE       cterm=NONE
  highlight! NonText         guifg=#393B40 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Whitespace      guifg=#2B2D30 guibg=NONE    gui=NONE       cterm=NONE
  highlight! SpecialKey      guifg=#4B5059 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Conceal         guifg=#4B5059 guibg=NONE    gui=NONE       cterm=NONE

  " Syntax Highlighting
  highlight! Comment         guifg=#7A7E85 guibg=NONE    gui=italic     cterm=italic
  highlight! SpecialComment  guifg=#7A7E85 guibg=NONE    gui=italic     cterm=italic
  highlight! Constant        guifg=#C77DBB guibg=NONE    gui=italic     cterm=italic
  highlight! String          guifg=#6AAB73 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Character       guifg=#6AAB73 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Number          guifg=#2AACB8 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Boolean         guifg=#CF8E6D guibg=NONE    gui=bold       cterm=bold
  highlight! Float           guifg=#2AACB8 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Identifier      guifg=#BCBEC4 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Function        guifg=#56A8F5 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Statement       guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Conditional     guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Repeat          guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Label           guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Operator        guifg=#BCBEC4 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Keyword         guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Exception       guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! PreProc         guifg=#B3AE60 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Include         guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Define          guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Macro           guifg=#B3AE60 guibg=NONE    gui=NONE       cterm=NONE
  highlight! PreCondit       guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Type            guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! StorageClass    guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Structure       guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Typedef         guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Special         guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! SpecialChar     guifg=#CF8E6D guibg=NONE    gui=NONE       cterm=NONE
  highlight! Tag             guifg=#56A8F5 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Delimiter       guifg=#BCBEC4 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Debug           guifg=#FA6675 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Underlined      guifg=#56A8F5 guibg=NONE    gui=underline  cterm=underline
  highlight! Ignore          guifg=#4B5059 guibg=NONE    gui=NONE       cterm=NONE
  highlight! Error           guifg=#FA6675 guibg=NONE    gui=undercurl  cterm=underline guisp=#FA6675
  highlight! Todo            guifg=#8BB33D guibg=NONE    gui=bold,italic cterm=bold,italic

  " Diffs & VCS
  highlight! DiffAdd         guifg=NONE    guibg=#294436 gui=NONE       cterm=NONE
  highlight! DiffChange      guifg=NONE    guibg=#385570 gui=NONE       cterm=NONE
  highlight! DiffDelete      guifg=NONE    guibg=#484A4A gui=NONE       cterm=NONE
  highlight! DiffText        guifg=NONE    guibg=#2E436E gui=NONE       cterm=NONE
  highlight! diffAdded       guifg=#6BCC62 guibg=NONE    gui=NONE       cterm=NONE
  highlight! diffRemoved     guifg=#F27481 guibg=NONE    gui=NONE       cterm=NONE
  highlight! diffChanged     guifg=#5594FA guibg=NONE    gui=NONE       cterm=NONE
  highlight! GitGutterAdd    guifg=#6BCC62 guibg=NONE    gui=NONE       cterm=NONE
  highlight! GitGutterChange guifg=#5594FA guibg=NONE    gui=NONE       cterm=NONE
  highlight! GitGutterDelete guifg=#F27481 guibg=NONE    gui=NONE       cterm=NONE

  " Diagnostics
  highlight! DiagnosticError guifg=#FA6675 guibg=NONE    gui=NONE       cterm=NONE
  highlight! DiagnosticWarn  guifg=#F3C863 guibg=NONE    gui=NONE       cterm=NONE
  highlight! DiagnosticInfo  guifg=#56A8F5 guibg=NONE    gui=NONE       cterm=NONE
  highlight! DiagnosticHint  guifg=#47CCBD guibg=NONE    gui=NONE       cterm=NONE

endif

" Common Links & Integrations
highlight! link QuickFixLine Search
highlight! link netrwDir Directory
highlight! link netrwClassify Directory
highlight! link pythonBuiltin Special
highlight! link pythonDecorator PreProc
highlight! link pythonDocstring Comment
highlight! link jsonKeyword Keyword
highlight! link yamlKey Keyword
highlight! link tomlKey Keyword
highlight! link markdownH1 Function
highlight! link markdownH2 Function
highlight! link markdownH3 Function
highlight! link markdownCode String
highlight! link markdownCodeBlock String
highlight! link markdownLinkText Underlined
