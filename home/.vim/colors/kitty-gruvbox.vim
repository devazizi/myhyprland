" kitty-gruvbox.vim - Gruvbox Dark & Light theme matching Kitty config
" Maintainer: Generated for ~/.config/kitty/{dark,light}-theme.auto.conf

if version > 580
  hi clear
  if exists('syntax_on')
    syntax reset
  endif
endif

let g:colors_name = 'kitty-gruvbox'

if &background ==# 'light'
  let s:bg0      = ['#fbf1c7', 230]
  let s:bg1      = ['#ebdbb2', 223]
  let s:bg2      = ['#d5c4a1', 250]
  let s:bg3      = ['#bdae93', 248]
  let s:fg0      = ['#282828', 235]
  let s:fg1      = ['#3c3836', 237]
  let s:fg2      = ['#504945', 239]
  let s:fg3      = ['#7c6f64', 243]
  let s:gray     = ['#928374', 245]
  let s:red      = ['#9d0006', 88]
  let s:green    = ['#79740e', 100]
  let s:yellow   = ['#b57614', 136]
  let s:blue     = ['#076678', 24]
  let s:purple   = ['#8f3f71', 96]
  let s:aqua     = ['#427b58', 66]
  let s:orange   = ['#af3a03', 130]
  let s:diff_add = ['#e8ebd5', 194]
  let s:diff_chg = ['#e5e9d9', 189]
  let s:diff_del = ['#f5d7d0', 224]
else
  let s:bg0      = ['#282828', 235]
  let s:bg1      = ['#3c3836', 237]
  let s:bg2      = ['#504945', 239]
  let s:bg3      = ['#665c54', 241]
  let s:fg0      = ['#fbf1c7', 230]
  let s:fg1      = ['#ebdbb2', 223]
  let s:fg2      = ['#d5c4a1', 250]
  let s:fg3      = ['#a89984', 246]
  let s:gray     = ['#928374', 245]
  let s:red      = ['#fb4934', 167]
  let s:green    = ['#b8bb26', 142]
  let s:yellow   = ['#fabd2f', 214]
  let s:blue     = ['#83a598', 109]
  let s:purple   = ['#d3869b', 175]
  let s:aqua     = ['#8ec07c', 108]
  let s:orange   = ['#fe8019', 208]
  let s:diff_add = ['#32361a', 22]
  let s:diff_chg = ['#2a3536', 23]
  let s:diff_del = ['#3c2422', 52]
endif

let s:none = ['NONE', 'NONE']

function! s:hi(group, fg, bg, ...) abort
  let l:attr = a:0 >= 1 ? a:1 : 'NONE'
  let l:cmd = 'highlight! ' . a:group
        \ . ' guifg=' . a:fg[0] . ' ctermfg=' . a:fg[1]
        \ . ' guibg=' . a:bg[0] . ' ctermbg=' . a:bg[1]
        \ . ' gui=' . l:attr . ' cterm=' . l:attr
  if a:0 >= 2 && a:2[0] !=# 'NONE'
    let l:cmd .= ' guisp=' . a:2[0]
  endif
  execute l:cmd
endfunction

" UI
call s:hi('Normal',       s:fg1,   s:bg0)
call s:hi('NormalNC',     s:fg2,   s:bg0)
call s:hi('Cursor',       s:bg0,   s:gray)
call s:hi('lCursor',      s:bg0,   s:gray)
call s:hi('CursorLine',   s:none,  s:bg1)
call s:hi('CursorColumn', s:none,  s:bg1)
call s:hi('ColorColumn',  s:none,  s:bg1)
call s:hi('LineNr',       s:gray,  s:bg0)
call s:hi('CursorLineNr', s:yellow, s:bg1, 'bold')
call s:hi('SignColumn',   s:gray,  s:bg0)
call s:hi('Folded',       s:gray,  s:bg1, 'italic')
call s:hi('FoldColumn',   s:gray,  s:bg0)
call s:hi('VertSplit',    s:bg2,   s:bg0)
call s:hi('WinSeparator', s:bg2,   s:bg0)
call s:hi('StatusLine',   s:fg1,   s:bg2, 'bold')
call s:hi('StatusLineNC', s:gray,  s:bg1)
call s:hi('TabLine',      s:fg3,   s:bg1)
call s:hi('TabLineFill',  s:fg3,   s:bg1)
call s:hi('TabLineSel',   s:bg0,   s:yellow, 'bold')
call s:hi('Pmenu',        s:fg1,   s:bg1)
call s:hi('PmenuSel',     s:bg0,   s:blue, 'bold')
call s:hi('PmenuSbar',    s:none,  s:bg2)
call s:hi('PmenuThumb',   s:none,  s:bg3)
call s:hi('Visual',       s:none,  s:bg2)
call s:hi('VisualNOS',    s:none,  s:bg2)
call s:hi('Search',       s:bg0,   s:yellow)
call s:hi('IncSearch',    s:bg0,   s:orange, 'bold')
call s:hi('CurSearch',    s:bg0,   s:orange, 'bold')
call s:hi('MatchParen',   s:orange, s:bg2, 'bold')
call s:hi('Directory',    s:green, s:none, 'bold')
call s:hi('Title',        s:green, s:none, 'bold')
call s:hi('ErrorMsg',     s:bg0,   s:red, 'bold')
call s:hi('WarningMsg',   s:orange, s:none, 'bold')
call s:hi('MoreMsg',      s:yellow, s:none, 'bold')
call s:hi('ModeMsg',      s:yellow, s:none, 'bold')
call s:hi('Question',     s:orange, s:none, 'bold')
call s:hi('NonText',      s:bg2,   s:none)
call s:hi('SpecialKey',   s:bg3,   s:none)
call s:hi('EndOfBuffer',  s:bg2,   s:none)
call s:hi('WildMenu',     s:bg0,   s:blue, 'bold')

" Diff & GitGutter
call s:hi('DiffAdd',          s:none,   s:diff_add)
call s:hi('DiffChange',       s:none,   s:diff_chg)
call s:hi('DiffDelete',       s:red,    s:diff_del)
call s:hi('DiffText',         s:bg0,    s:yellow, 'bold')
call s:hi('GitGutterAdd',     s:green,  s:bg0)
call s:hi('GitGutterChange',  s:aqua,   s:bg0)
call s:hi('GitGutterDelete',  s:red,    s:bg0)

" Spelling
call s:hi('SpellBad',   s:none, s:none, 'undercurl', s:red)
call s:hi('SpellCap',   s:none, s:none, 'undercurl', s:blue)
call s:hi('SpellLocal', s:none, s:none, 'undercurl', s:aqua)
call s:hi('SpellRare',  s:none, s:none, 'undercurl', s:purple)

" Syntax
call s:hi('Comment',      s:gray,   s:none, 'italic')
call s:hi('Constant',     s:purple, s:none)
call s:hi('String',       s:green,  s:none)
call s:hi('Character',    s:purple, s:none)
call s:hi('Number',       s:purple, s:none)
call s:hi('Boolean',      s:purple, s:none)
call s:hi('Float',        s:purple, s:none)
call s:hi('Identifier',   s:blue,   s:none)
call s:hi('Function',     s:green,  s:none, 'bold')
call s:hi('Statement',    s:red,    s:none)
call s:hi('Conditional',  s:red,    s:none)
call s:hi('Repeat',       s:red,    s:none)
call s:hi('Label',        s:red,    s:none)
call s:hi('Operator',     s:fg1,    s:none)
call s:hi('Keyword',      s:red,    s:none)
call s:hi('Exception',    s:red,    s:none)
call s:hi('PreProc',      s:aqua,   s:none)
call s:hi('Include',      s:aqua,   s:none)
call s:hi('Define',       s:aqua,   s:none)
call s:hi('Macro',        s:aqua,   s:none)
call s:hi('PreCondit',    s:aqua,   s:none)
call s:hi('Type',         s:yellow, s:none)
call s:hi('StorageClass', s:orange, s:none)
call s:hi('Structure',    s:aqua,   s:none)
call s:hi('Typedef',      s:yellow, s:none)
call s:hi('Special',      s:orange, s:none)
call s:hi('SpecialChar',  s:orange, s:none)
call s:hi('Tag',          s:orange, s:none)
call s:hi('Delimiter',    s:orange, s:none)
call s:hi('SpecialComment', s:red,  s:none)
call s:hi('Debug',        s:red,    s:none)
call s:hi('Underlined',   s:blue,   s:none, 'underline')
call s:hi('Ignore',       s:gray,   s:none)
call s:hi('Error',        s:bg0,    s:red, 'bold')
call s:hi('Todo',         s:bg0,    s:yellow, 'bold')

" Statusline groups (used by ~/.vimrc)
call s:hi('StatusNormal',  s:bg0, s:yellow, 'bold')
call s:hi('StatusInsert',  s:bg0, s:green,  'bold')
call s:hi('StatusVisual',  s:bg0, s:orange, 'bold')
call s:hi('StatusReplace', s:bg0, s:red,    'bold')
call s:hi('StatusText',    s:fg1, s:bg1)
call s:hi('StatusMeta',    s:yellow, s:bg2)

delfunction s:hi
