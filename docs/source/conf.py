import os
import sys
sys.path.insert(0, os.path.abspath('../../src'))  # Points Sphinx to your code

# The short X.Y version
version = 'v0.3'
# The full version, including alpha/beta/rc tags
release = 'v0.3.0'

# conf.py
language = 'en'  # The default language of your source files
# locale_dirs = ['../locale/']   # Path where translations will be stored
gettext_compact = False     # Optional: creates a file per page instead of one giant file

project = 'ebloky'
author = 'noobun'
# include a copyright notice in the rendered footer
copyright = '© 2026 noobun'

extensions = [
    'sphinx.ext.autodoc',
    'myst_parser',
    'sphinxcontrib.mermaid',
    'sphinx_design'
]

# Tell Sphinx to look for both file types
source_suffix = {
    '.rst': 'restructuredtext',
    '.md': 'markdown',
}


html_theme = 'sphinx_rtd_theme'
html_theme_options = {}

# show last updated timestamp and hide default Sphinx branding
html_last_updated_fmt = '%b %d, %Y, %H:%M:%S'
html_show_sphinx = False
