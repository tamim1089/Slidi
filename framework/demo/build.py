"""Demo deck built through the framework. Every template choice below was made
by asking the validator, not by eye."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from pathlib import Path
from slidi.blocks import Prose, Figure, Table, Equation, Callouts, Refs
from slidi.templates import BY_NAME, TEMPLATES
from slidi.deck import Slide, Idea, Deck
from slidi.render import render_deck

D = Path(__file__).parent
F = lambda n: Figure.measure(D/'public/figs'/n, src=f'/figs/{n}')

curve, ops = F('ec-add.png'), F('bls12381-ops.png')
schnorr = F('schnorr.png')
# torsion.png was rejected by the validator: 1785x1549, nearly square, it
# needs 759px of width for its lettering and no slot on any template can
# give a square figure that much. It needs cropping, not a different layout.

title = Slide(BY_NAME['TITLE'], {
  'title': Prose(['Selective disclosure credentials for consortium healthcare']),
  'byline': Prose(['Department of Computer Science, Abu Dhabi University'])},
  notes='White, quiet. The thesis is spoken, never printed.')

opener = Slide(BY_NAME['SECTION_OPEN'], {
  'header': Prose(['A pairing is expensive, and that decides the primitive']),
  'lede': Prose(['Everything after this is a consequence of one measurement.'])},
  notes='Do not read the header. State the measurement and let them read it.')

# portrait figure: only a tall slot gives it the width its lettering needs
land = Slide(BY_NAME['FIGURE_FULL'], {
  'figure': curve,
  'line': Prose(['The chord rule turns a set of points into a group. Nothing else '
                 'about the geometry is used again.'])},
  refs=Refs(['Costello, Pairings for Beginners, Fig. 2.5']),
  notes='Say: assumption, heavily attacked since 1985. Not a theorem.')

build = Slide(BY_NAME['FIGURE_FULL_NOTE'], {
  'figure': schnorr,
  'note': Prose(['Three moves. The commitment is fixed before the challenge exists, '
                 'and the response carries the witness masked by fresh randomness.',
                 'Reusing that randomness gives a verifier two equations in two '
                 'unknowns, which solve.'])},
  refs=Refs(['Boneh and Shoup, Fig. 19.1: Schnorr identification']),
  notes='This is how signing keys were extracted from production ECDSA.')

dense = Slide(BY_NAME['TABLE_LEDE'], {
  'lede': Prose(['One pairing is roughly seventy-seven thousand field multiplications, '
                 'and about nine G1 scalar multiplications.']),
  'table': Table(['BBS+ verification, ten attributes','Count','Cost'],
     [['pairings','2','5.276 ms'],['G1 scalar multiplications','10','2.979 ms'],
      ['G1 additions','~11','0.013 ms'],['total','','8.27 ms']]),
  'note': Prose(['Two thirds of the cost is two operations, and the pairing term is '
                 'constant in the schema size.'])},
  refs=Refs(['Doerner et al., IACR ePrint 2023/602, Table 1']),
  notes='Stay silent while they read the table. Then one sentence.')

app = Slide(BY_NAME['APPLICATION'], {
  'scenario': Prose(['A ward gateway serves forty infusion pumps and polls each one '
                     'every thirty seconds.']),
  'table': Table(['Quantity','Value'],
     [['verifications per hour','4,800'],['at 8.27 ms each','11 s of CPU per hour'],
      ['at 400 ms each','32 min per hour, impossible']]),
  'consequence': Prose(['The cost model decides whether the controller already in the '
                        'ward is sufficient, or whether the design needs a gateway.'])},
  notes='This is the slide a deployer remembers.')

eq = Slide(BY_NAME['EQUATION_HERO'], {
  'equation': Equation(r'e\big(A,\ X\cdot g_2^{\,e}\big) \;=\; e\big(B,\ g_2\big)'),
  # maths anywhere: any $...$ span in any block becomes KaTeX
  'callouts': Callouts([('$A$','the signature element, one G1 point, 48 bytes'),
                        ('$X = g_2^{x}$','the issuer public key, from the ledger'),
                        ('$e$','a fresh per-signature scalar'),
                        ('$B$','the commitment to every attribute')]),
  'note': Prose(['Note the shape of the exponent $1/(x+e)$; it is what obstructs '
                 'threshold issuance.'])},
  notes='Point at X while saying the issuer key is here.')

idea = Idea('Pairing cost', opener=opener, slides=[land, build, dense, app, eq])
deck = Deck('demo', title_slide=title, ideas=[idea])
print(deck.report())
r = render_deck(deck, D)
print(f"\nrendered {r['slides']} slides")
