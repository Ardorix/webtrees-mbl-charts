# Copyright (C) 2026 Ardorix. SPDX-License-Identifier: GPL-3.0-or-later
"""British <-> American spelling for the words this project uses."""
import re
PAIRS = [  # (British, American) stems; longer words first
    ('colourful', 'colorful'), ('coloured', 'colored'), ('colours', 'colors'), ('colour', 'color'),
    ('centred', 'centered'), ('centring', 'centering'), ('centres', 'centers'), ('centre', 'center'),
    ('licences', 'licenses'), ('licence', 'license'),
    ('honoured', 'honored'), ('honour', 'honor'),
    ('greyed', 'grayed'), ('grey', 'gray'),
    ('favourites', 'favorites'), ('favourite', 'favorite'),
    ('behaviours', 'behaviors'), ('behaviour', 'behavior'),
    ('organised', 'organized'), ('organises', 'organizes'), ('organising', 'organizing'), ('organise', 'organize'),
    ('recognised', 'recognized'), ('recognise', 'recognize'),
    ('analysed', 'analyzed'), ('analyse', 'analyze'),
    ('catalogue', 'catalog'), ('travelled', 'traveled'), ('cancelled', 'canceled'),
    ('labelled', 'labeled'), ('labelling', 'labeling'), ('modelled', 'modeled'),
    ('summarise', 'summarize'), ('customise', 'customize'), ('customised', 'customized'),
]

def _swap(text, pairs):
    for a, b in pairs:
        def rep(m, b=b):
            w = m.group(0)
            return b.upper() if w.isupper() else (b[0].upper() + b[1:] if w[0].isupper() else b)
        text = re.sub(r'(?<![\w-])' + a + r'(?![\w-])', rep, text, flags=re.I)
    return text

def to_american(text):
    return _swap(text, PAIRS)

# Proper names keep their own spelling in both versions.
KEEP = ['General Public License']

def to_british(text):
    for i, k in enumerate(KEEP):
        text = text.replace(k, f'\x00{i}\x00')
    text = _swap(text, [(b, a) for a, b in PAIRS])
    for i, k in enumerate(KEEP):
        text = text.replace(f'\x00{i}\x00', k)
    return text
