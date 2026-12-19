" ==============================================================================
"  VIM & NEOVIM CONFIGURATION - Standard Editing & Modern Theme
" ==============================================================================

" --- 1. Bootstrap & Core Settings -------------------------------------------
set nocompatible
filetype plugin indent on
syntax enable

" Disable unnecessary legacy plugins for faster startup
let g:loaded_gzip              = 1
let g:loaded_zip               = 1
let g:loaded_zipPlugin         = 1
let g:loaded_2html_plugin      = 1
let g:loaded_vimballPlugin     = 1
let g:loaded_getscriptPlugin   = 1
let g:netrw_fastbrowse         = 2

" Automatic vim-plug Bootstrapping
let data_dir = has('nvim') ? stdpath('data') . '/site' : expand('~/.vim')
if empty(glob(data_dir . '/autoload/plug.vim'))
  silent execute '!curl -fLo ' . data_dir . '/autoload/plug.vim --create-dirs https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim'
  autocmd VimEnter * PlugInstall --sync | source $MYVIMRC
endif

" --- 2. Plugins --------------------------------------------------------------
call plug#begin(has('nvim') ? stdpath('data') . '/plugged' : '~/.vim/plugged')
  Plug 'morhetz/gruvbox'
  Plug 'altercation/vim-colors-solarized'
  Plug 'lifepillar/vim-solarized8'
  Plug 'rakr/vim-one'
  Plug 'sainnhe/everforest'
  Plug 'vinitkumar/oscura-vim'
  Plug 'joshdick/onedark.vim'
  Plug 'uloco/vim-bluloco-dark'
  if has('nvim')
    Plug 'rktjmp/lush.nvim'
    Plug 'uloco/bluloco.nvim'
    Plug 'ntk148v/lauds'
    Plug 'nickkadutskyi/jb.nvim'
  endif
  Plug 'tpope/vim-commentary'                   " Quick commenting with gcc / gc
  Plug 'tpope/vim-surround'                     " Surround text with quotes/brackets
  Plug 'junegunn/fzf', { 'do': { -> fzf#install() } }
  Plug 'junegunn/fzf.vim'                       " Fast fuzzy finder (:Files, :Rg, :Buffers)
  Plug 'tpope/vim-fugitive'                     " Git integration (:G, :Git)
  Plug 'airblade/vim-gitgutter'                 " Git diff signs in signcolumn
  Plug 'christoomey/vim-tmux-navigator'         " C-h/j/k/l across vim splits and tmux panes
  Plug 'neoclide/coc.nvim', {'branch': 'release'} " VS Code-style IntelliSense (LSP + autocomplete)
call plug#end()

" --- 3. Color Theme & Display ------------------------------------------------
let g:solarized_termcolors = 256

function! s:SystemColorScheme() abort
  let l:state_file = expand('~/.local/state/alihypr/theme-mode')
  if filereadable(l:state_file)
    let l:lines = readfile(l:state_file, '', 1)
    if !empty(l:lines) && l:lines[0] ==# 'light'
      return 'light'
    endif
    return 'dark'
  endif
  if executable('dbus-send')
    let l:out = system('dbus-send --session --print-reply=literal --dest=org.freedesktop.portal.Desktop /org/freedesktop/portal/desktop org.freedesktop.portal.Settings.Read string:org.freedesktop.appearance string:color-scheme 2>/dev/null')
    if l:out =~# 'uint32\s\+2\>'
      return 'light'
    endif
  endif
  return 'dark'
endfunction

function! s:ApplyKittyGruvbox() abort
  let l:bg = s:SystemColorScheme()
  if &background !=# l:bg || get(g:, 'colors_name', '') !=# 'kitty-gruvbox'
    let &background = l:bg
    silent! colorscheme kitty-gruvbox
  endif
endfunction

let &background = s:SystemColorScheme()

" Set theme
silent! colorscheme kitty-gruvbox
if !exists('g:colors_name')
  silent! colorscheme gruvbox
endif
if !exists('g:colors_name')
  silent! colorscheme desert
endif
if !exists('g:colors_name')
  silent! colorscheme solarized8
endif
if !exists('g:colors_name')
  silent! colorscheme shine
endif
if !exists('g:colors_name')
  silent! colorscheme bluloco
endif
if !exists('g:colors_name')
  silent! colorscheme bluloco-dark
endif
if !exists('g:colors_name')
  silent! colorscheme one
endif

" altercation/vim-colors-solarized targets cterm (16/256) colors in terminal mode.
" When termguicolors is enabled in terminal mode, Vim ignores cterm highlights.
" Keep termguicolors for GUI or themes with 24-bit TrueColor support.
if !has('gui_running') && get(g:, 'colors_name', '') ==# 'solarized'
  set notermguicolors
elseif has('termguicolors')
  set termguicolors
endif

" Standard Display Settings
set number                      " Simple, standard line numbers (no relative numbers)
set cursorline                  " Highlight current line
set signcolumn=yes              " Sign column enabled
set colorcolumn=120             " Visual line guide at column 120
set scrolloff=5                 " Keep 5 lines visible above/below cursor

" --- 4. Standard Editing & Indentation (Clean Vim Defaults) -----------------
set expandtab                   " Convert tabs to spaces
set tabstop=4                   " 4 spaces per tab
set shiftwidth=4                " 4 spaces per indent
set autoindent                  " Standard auto-indent

set hlsearch                    " Highlight search results
set incsearch                   " Incremental search as you type
set ignorecase                  " Case-insensitive search...
set smartcase                   " ...unless capital letters are typed

" Persistent Undo & Swap Directory Management
set undofile                    " Persistent undo
set undodir=~/.vim/undo//
set directory=~/.vim/swaps//
set nobackup nowritebackup

" Disable swap and undo file generation for temporary subshell files (/tmp, .git)
autocmd BufNewFile,BufRead /tmp/*,*/.git/* setlocal noswapfile noundofile

" Custom FileType overrides for kubectl YAML & Git commit messages
autocmd FileType yaml,yml setlocal ts=2 sw=2 sts=2 expandtab
autocmd FileType gitcommit setlocal spell textwidth=72

if has('clipboard')
  set clipboard+=unnamedplus,unnamed
endif

" --- 5. Simple Helper Shortcuts (No Invasive Remappings) --------------------
let mapleader = " "

" Convenient Shortcuts
nnoremap <leader>w :w<CR>
nnoremap <leader>q :q<CR>
nnoremap <leader>h :nohlsearch<CR>
nnoremap <leader>f :Files<CR>
nnoremap <leader>b :Buffers<CR>

" --- 5b. IntelliSense / Autocomplete (coc.nvim) -------------------------------
set updatetime=300
set shortmess+=c

let g:coc_global_extensions = [
      \ 'coc-json',
      \ 'coc-pyright',
      \ 'coc-tsserver',
      \ 'coc-clangd',
      \ 'coc-sh',
      \ 'coc-yaml',
      \ 'coc-lua',
      \ 'coc-snippets',
      \ ]

" Tab / Shift-Tab to navigate completion menu, Enter to confirm
inoremap <silent><expr> <TAB>
      \ coc#pum#visible() ? coc#pum#next(1) :
      \ CheckBackspace() ? "\<Tab>" :
      \ coc#refresh()
inoremap <expr><S-TAB> coc#pum#visible() ? coc#pum#prev(1) : "\<C-h>"
inoremap <silent><expr> <CR> coc#pum#visible() ? coc#pum#confirm() : "\<CR>"

function! CheckBackspace() abort
  let col = col('.') - 1
  return !col || getline('.')[col - 1] =~# '\s'
endfunction

" Manually trigger completion
inoremap <silent><expr> <c-space> coc#refresh()

" LSP navigation & actions
nmap <silent> gd <Plug>(coc-definition)
nmap <silent> gy <Plug>(coc-type-definition)
nmap <silent> gi <Plug>(coc-implementation)
nmap <silent> gr <Plug>(coc-references)
nmap <silent> [g <Plug>(coc-diagnostic-prev)
nmap <silent> ]g <Plug>(coc-diagnostic-next)
nmap <leader>rn <Plug>(coc-rename)
xmap <leader>ca <Plug>(coc-codeaction-selected)
nmap <leader>ca <Plug>(coc-codeaction-selected)
nnoremap <silent> <leader>d :<C-u>CocList diagnostics<cr>

" Show hover documentation with K
nnoremap <silent> K :call ShowDocumentation()<CR>
function! ShowDocumentation()
  if CocAction('hasProvider', 'hover')
    call CocActionAsync('doHover')
  else
    call feedkeys('K', 'in')
  endif
endfunction

" --- 6. Status Line ---------------------------------------------------------
set laststatus=2

function! ModeColor()
  let l:mode = mode()
  if l:mode ==# 'n'  | return '%#StatusNormal#' | endif
  if l:mode ==# 'i'  | return '%#StatusInsert#' | endif
  if l:mode ==# 'v' || l:mode ==# 'V' || l:mode ==# ' ' | return '%#StatusVisual#' | endif
  if l:mode ==# 'R'  | return '%#StatusReplace#' | endif
  return '%#StatusNormal#'
endfunction

if get(g:, 'colors_name', '') ==# 'kitty-gruvbox'
  " Statusline groups are already defined inside colors/kitty-gruvbox.vim
elseif get(g:, 'colors_name', '') =~# 'solarized'
  highlight StatusNormal  cterm=bold ctermfg=230 ctermbg=33  gui=bold guifg=#fdf6e3 guibg=#268bd2
  highlight StatusInsert  cterm=bold ctermfg=230 ctermbg=64  gui=bold guifg=#fdf6e3 guibg=#859900
  highlight StatusVisual  cterm=bold ctermfg=230 ctermbg=166 gui=bold guifg=#fdf6e3 guibg=#cb4b16
  highlight StatusReplace cterm=bold ctermfg=230 ctermbg=160 gui=bold guifg=#fdf6e3 guibg=#dc322f
  highlight StatusText    cterm=NONE ctermfg=240 ctermbg=254 gui=NONE guifg=#586e75 guibg=#eee8d5
  highlight StatusMeta    cterm=NONE ctermfg=33  ctermbg=254 gui=NONE guifg=#268bd2 guibg=#eee8d5
elseif get(g:, 'colors_name', '') ==# 'gruvbox'
  highlight StatusNormal  guifg=#282828 guibg=#fabd2f gui=bold
  highlight StatusInsert  guifg=#282828 guibg=#b8bb26 gui=bold
  highlight StatusVisual  guifg=#282828 guibg=#fe8019 gui=bold
  highlight StatusReplace guifg=#282828 guibg=#fb4934 gui=bold
  highlight StatusText    guifg=#ebdbb2 guibg=#3c3836
  highlight StatusMeta    guifg=#fabd2f guibg=#504945
elseif get(g:, 'colors_name', '') ==# 'lauds'
  highlight StatusNormal  guifg=#FFFCF0 guibg=#B45A20 gui=bold
  highlight StatusInsert  guifg=#FFFCF0 guibg=#147A65 gui=bold
  highlight StatusVisual  guifg=#FFFCF0 guibg=#5F6166 gui=bold
  highlight StatusReplace guifg=#FFFCF0 guibg=#C1503F gui=bold
  highlight StatusText    guifg=#5F6166 guibg=#EDE8DC
  highlight StatusMeta    guifg=#B45A20 guibg=#F7F3E8
else
  highlight StatusNormal  guifg=#15161e guibg=#7aa2f7 gui=bold
  highlight StatusInsert  guifg=#15161e guibg=#9ece6a gui=bold
  highlight StatusVisual  guifg=#15161e guibg=#bb9af7 gui=bold
  highlight StatusReplace guifg=#15161e guibg=#f7768e gui=bold
  highlight StatusText    guifg=#c0caf5 guibg=#24283b
  highlight StatusMeta    guifg=#7dcfff guibg=#16161e
endif

set statusline=
set statusline+=%{ModeColor()}\ %{toupper(mode())}\ 
set statusline+=%#StatusText#\ %f\ %M%R
set statusline+=%=
set statusline+=%#StatusMeta#\ %Y\ \ %{&fileencoding?&fileencoding:&encoding}\ \ %l/%L:%c\ 

augroup KittyGruvboxAuto
  autocmd!
  autocmd FocusGained * call s:ApplyKittyGruvbox()
augroup END

command! ToggleTheme let &background = (&background ==# 'dark' ? 'light' : 'dark') | colorscheme kitty-gruvbox
