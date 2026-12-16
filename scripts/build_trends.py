#!/usr/bin/python3
"""Usage: /usr/bin/python3 -I scripts/build_trends.py <repo root> templates/trends.html

Build docs/pages/trends.html: nominal, real (2025 dollars) and real per-person
ten-year tables. Inputs are copied from the source copies the other pages use;
CPI and population from the Statistics Canada excerpts. Run with -I."""
import re, sys, os, html

ROOT = sys.argv[1]
SRC = os.path.join(ROOT, 'docs', 'sources')
OUT = os.path.join(ROOT, 'docs', 'pages', 'trends.html')

FY = ['2016-17', '2017-18', '2018-19', '2019-20', '2020-21', '2021-22', '2022-23', '2023-24', '2024-25', '2025-26']
CY = [int(f[:4]) for f in FY]

# --- Statistics Canada (copied from the CSV excerpts) ---
CPI_CA = {2016: 128.4, 2017: 130.4, 2018: 133.4, 2019: 136.0, 2020: 137.0, 2021: 141.6, 2022: 151.2, 2023: 157.1, 2024: 160.9, 2025: 164.2}
CPI_ON = {2016: 129.7, 2017: 131.9, 2018: 135.0, 2019: 137.5, 2020: 138.4, 2021: 143.2, 2022: 152.9, 2023: 158.7, 2024: 162.5, 2025: 165.6}
POP_CA = {2016: 36110803, 2017: 36545075, 2018: 37072620, 2019: 37618495, 2020: 38028638, 2021: 38239864, 2022: 38945628, 2023: 40022704, 2024: 41162593, 2025: 41608982}
POP_ON = {2016: 13876500, 2017: 14078499, 2018: 14326746, 2019: 14573565, 2020: 14761811, 2021: 14842488, 2022: 15155192, 2023: 15618269, 2024: 16090358, 2025: 16216961}
BASE = 2025

# Check every CPI and population value appears in the source excerpt.
def table_text(f):
  return re.sub(r'>\s+<', '><', open(os.path.join(SRC, f), encoding='utf-8').read())
cpi_t, pop_t = table_text('ca-statcan-cpi-annual-2025.html'), table_text('ca-statcan-population-2026.html')
for y in CPI_CA:
  assert '<td>%d</td><td>%s</td><td>%s</td>' % (y, CPI_CA[y], CPI_ON[y]) in cpi_t, y
  assert '<td>%d</td><td>%d</td><td>%d</td>' % (y, POP_CA[y], POP_ON[y]) in pop_t, y

# --- references ---
REFS = []  # list of file names, in order of first use
def R(target):
  f, _, a = target.partition('#')
  s = open(os.path.join(SRC, f), encoding='utf-8').read()
  assert 'id="%s"' % a in s, target
  if f not in REFS:
    REFS.append(f)
  return '<a class="ref" href="../sources/%s#%s">[%d]</a>' % (f, a, REFS.index(f) + 1)

def refs_in(text):
  return re.sub(r'\{R:([^}]+)\}', lambda m: R(ALIAS.get(m.group(1), m.group(1))), text)

# Source anchors reused from the other pages
FRT7 = 'ca-fin-fiscal-reference-tables-2026-part-2.html#table-7-expenses-millions-of-dollars'
FRT10 = 'ca-fin-fiscal-reference-tables-2026-part-2.html#table-10-major-transfers-to-persons-millions-of-dollars'
FRT11 = 'ca-fin-fiscal-reference-tables-2026-part-2.html#table-11-major-transfers-to-provinces-territories-and-munici'
FRT12 = 'ca-fin-fiscal-reference-tables-2026-part-3.html#table-12-direct-program-expenses-millions-of-dollars'
AFR = 'ca-fin-annual-financial-report-2025-26.html#expenses-compared-to-202425'
CPI = 'ca-statcan-cpi-annual-2025.html#all-items-cpi-annual-average-2002100'
CPIN = 'ca-statcan-cpi-annual-2025.html#table-notes'
POP = 'ca-statcan-population-2026.html#population-on-july-1-persons'
POPN = 'ca-statcan-population-2026.html#table-notes'
FES = 'on-fin-fes-2026-ch3.html#details-of-ontarios-finances'
PA = {
  '2016-17': 'on-tbs-public-accounts-2017-18-annual-report.html#details-of-2017-18-actual-results-billions-table-2',
  '2017-18': 'on-tbs-public-accounts-2018-19-annual-report.html#details-of-2018-19-actual-results-billions-table-3',
  '2018-19': 'on-tbs-public-accounts-2019-20-annual-report.html#details-of-201920-actual-results-billions-table-3',
  '2019-20': 'on-tbs-public-accounts-2020-21-annual-report.html#details-of-202021-actual-results-billions-table-3',
  '2020-21': 'on-tbs-public-accounts-2021-22-annual-report.html#details-of-202122-actual-results-billions-table-3',
  '2021-22': 'on-tbs-public-accounts-2022-23-annual-report.html#expense',
  '2022-23': 'on-tbs-public-accounts-2023-24-annual-report.html#expense',
  '2023-24': 'on-tbs-public-accounts-2024-25-annual-report.html#expense',
  '2024-25': 'on-tbs-public-accounts-2025-26-annual-report.html#expense',
  '2025-26': 'on-tbs-public-accounts-2025-26-annual-report.html#expense',
}
PAREV = {
  '2016-17': 'on-tbs-public-accounts-2017-18-annual-report.html#details-of-2017-18-actual-results-billions-table-2',
  '2017-18': 'on-tbs-public-accounts-2017-18-annual-report.html#details-of-2017-18-actual-results-billions-table-2',
  '2018-19': 'on-tbs-public-accounts-2018-19-annual-report.html#details-of-2018-19-actual-results-billions-table-2',
  '2019-20': 'on-tbs-public-accounts-2019-20-annual-report.html#details-of-201920-actual-results-billions-table-2',
  '2020-21': 'on-tbs-public-accounts-2020-21-annual-report.html#details-of-202021-actual-results-billions-table-2',
  '2021-22': 'on-tbs-public-accounts-2021-22-annual-report.html#details-of-202122-actual-results-billions-table-2',
  '2022-23': 'on-tbs-public-accounts-2022-23-annual-report.html#revenue',
  '2023-24': 'on-tbs-public-accounts-2023-24-annual-report.html#revenue',
  '2024-25': 'on-tbs-public-accounts-2024-25-annual-report.html#revenue',
  '2025-26': 'on-tbs-public-accounts-2025-26-annual-report.html#revenue',
}
MFT = 'ca-fin-major-federal-transfers-2027-28.html#federal-support-to-ontario'
MTO = {
  '2016-17': 'on-fin-budget-2019-ch3.html#vision-statement-21',
  '2017-18': 'on-fin-budget-2019-ch3.html#vision-statement-21',
  '2018-19': 'on-fin-budget-2021-ch3.html#details-of-ontarios-finances',
  '2019-20': 'on-fin-budget-2021-ch3.html#details-of-ontarios-finances',
  '2020-21': 'on-fin-budget-2023-ch3.html#details-of-ontarios-finances',
  '2021-22': 'on-fin-budget-2024-ch3.html#details-of-ontarios-finances',
  '2022-23': 'on-fin-budget-2024-ch3.html#details-of-ontarios-finances',
  '2023-24': FES, '2024-25': FES, '2025-26': FES,
}
CAP = {
  '2016-17': 'on-tbs-public-accounts-2016-17-annual-report.html#2016-17-infrastructure-expenditures-billions-table-4',
  '2017-18': 'on-tbs-public-accounts-2017-18-annual-report.html#infrastructure-expenditures-2017-18-billions-table-4',
  '2018-19': 'on-tbs-public-accounts-2018-19-annual-report.html#infrastructure-expenditures-201819-billions-table-5',
  '2019-20': 'on-tbs-public-accounts-2019-20-annual-report.html#infrastructure-expenditures-201920-billions-table-5',
  '2020-21': 'on-tbs-public-accounts-2020-21-annual-report.html#infrastructure-expenditures-202021-billions-table-6',
  '2021-22': 'on-tbs-public-accounts-2021-22-annual-report.html#infrastructure-expenditures-202122-billions-table-6',
  '2022-23': 'on-tbs-public-accounts-2022-23-annual-report.html#infrastructure-expenditures',
  '2023-24': 'on-tbs-public-accounts-2023-24-annual-report.html#infrastructure-expenditures',
  '2024-25': 'on-tbs-public-accounts-2024-25-annual-report.html#infrastructure-expenditures',
  '2025-26': 'on-tbs-public-accounts-2025-26-annual-report.html#infrastructure-expenditures',
}
DEBT_ON_2016 = 'on-tbs-public-accounts-2017-18-annual-report.html#details-of-2017-18-actual-results-billions-table-2'

N = None
# --- series: name -> (values by FY, unit 'M' or 'B', jurisdiction 'ca' or 'on') ---
FED = [
  ('Total expenses', [309825, 330177, 346182, 373523, 644175, 503592, 483137, 521425, 547299, 565728], FRT7, True),
  ('Major transfers to persons', [90938, 93791, 96136, 107060, 200087, 141505, 112237, 120667, 133748, 141671], FRT7, True),
  ('&nbsp;&nbsp;Old Age Security (seniors)', [48162, 50644, 53366, 56227, 58529, 60774, 69392, 76036, 80294, 82741], FRT10, False),
  ('&nbsp;&nbsp;Children\'s benefits', [22065, 23432, 23882, 24344, 27370, 26226, 24553, 26339, 28574, 30100], FRT10, False),
  ('&nbsp;&nbsp;Employment Insurance', [20711, 19715, 18888, 21750, 58356, 38923, 21836, 23130, 24880, 28830], FRT10, False),
  ('Major transfers to other governments', [68652, 70519, 75925, 79175, 106653, 88386, 90784, 100173, 105101, 110841], FRT7, True),
  ('&nbsp;&nbsp;Canada Health and Social Transfer', [49405, 50872, 52729, 55457, 60903, 60607, 63079, 65848, 68979, 72078], FRT11, False),
  ('&nbsp;&nbsp;All other major transfers (derived)', [19247, 19647, 23196, 23718, 45750, 27779, 27705, 34325, 36122, 38763], FRT7, False),
  ('Direct program expenses', [119099, 133626, 141830, 149596, 297216, 235214, 228538, 235965, 235425, 241727], FRT7, True),
  ('&nbsp;&nbsp;Other transfer payments', [41580, 47138, 51753, 54405, 97961, 88478, 99199, 95951, 104971, 110686], FRT12, False),
  ('&nbsp;&nbsp;Operating costs (other direct program expenses)', [77519, 86488, 90077, 95191, 119089, 124445, 129596, 140014, 130454, 131041], FRT12, False),
  ('Net actuarial losses (pension accounting, note c)', [9904, 10352, 8361, 10609, 15295, 10186, 9627, 7489, 4020, 13640], FRT7, True),
  ('Public debt charges (interest)', [21232, 21889, 23266, 24447, 20358, 24487, 34955, 47273, 53410, 53541], FRT7, True),
]
# derived row check: other = total transfers to governments - CHST
for i in range(10):
  assert FED[7][1][i] == FED[5][1][i] - FED[6][1][i], i

ONT = [
  ('Health', [56.0, 59.1, 61.9, 63.7, 69.5, 75.8, 78.5, 85.5, 90.9, 97.5]),
  ('Education (schools and child care)', [26.6, 27.3, 28.7, 30.2, 31.3, 30.0, 34.5, 37.2, 37.8, 40.1]),
  ('Postsecondary (note b)', [10.1, 11.1, 12.0, 10.5, 9.8, 10.6, 11.8, 13.2, 14.1, 13.9]),
  ('Children\'s and social services', [16.1, 16.4, 16.9, 17.1, 17.4, 17.1, 18.1, 19.4, 20.5, 21.4]),
  ('Justice', [4.6, 4.2, 4.4, 4.7, 4.8, 5.0, 5.4, 6.0, 7.1, 7.2]),
  ('Other programs', [18.0, 24.3, 24.8, 26.0, 36.2, 32.1, 38.0, 33.9, 40.5, 40.7]),
  ('Total program expense', [131.4, 142.4, 148.7, 152.3, 169.0, 170.5, 186.4, 195.2, 210.9, 220.9]),
  ('Interest and other debt servicing (note a)', [11.7, 12.5, 13.3, 13.5, 13.1, 13.3, 13.9, 14.5, 15.1, 15.5]),
  ('Total expense (note a)', [143.1, 155.0, 162.1, 165.7, 182.0, 183.8, 200.3, 209.7, 226.0, 236.3]),
]
TRANSFERS_PA = [24.5, 24.9, 25.1, 25.4, 33.9, 30.6, 31.3, 34.3, 36.6, 39.1]  # $B
MAJOR = {  # $M, Finance Canada allocations, 2018-19 on
  'cht': [N, N, 14904, 15618, 16232, 16710, 17586, 19266, 20378, 21313],
  'cst': [N, N, 5470, 5642, 5824, 5996, 6200, 6400, 6616, 6788],
  'tot': [N, N, 21337, 21260, 22056, 22706, 23786, 26087, 27569, 28647],
}
ON_INT_M = [11700, 12506, 13332, 13471, 13063, 13302, 13935, 14461, 15122, 15451]
MTO_M = [3644, 4522, 4833, 5138, 7283, 5780, 6633, 7359, 7267, 8437]
CAP_B = [6.0, 7.4, 7.3, 7.1, 7.9, 8.9, 9.5, 11.5, 15.5, 15.5]

# Value checks against source copies, where the figure is printed in the source.
def has(f, s):
  return s in re.sub(r'<[^>]+>', ' ', open(os.path.join(SRC, f.split('#')[0]), encoding='utf-8').read())
warn = []
for name, vals, src, _ in FED:
  for v in vals:
    if 'derived' not in name and not has(src, '{:,}'.format(v)):
      warn.append((name, v, src))
for i, f in enumerate(FY):
  for v in (MAJOR['cht'][i], MAJOR['cst'][i], MAJOR['tot'][i]):
    if v and not has(MFT, '{:,}'.format(v)):
      warn.append(('major', v))
  if not has(MTO[f], '{:,}'.format(MTO_M[i])) and not has(MTO[f], str(MTO_M[i])):
    warn.append(('mto', f, MTO_M[i]))
  if i >= 1 and not has(FES, '{:,}'.format(ON_INT_M[i])):
    warn.append(('on int', f, ON_INT_M[i]))
  for name, vals in ONT[:7]:
    if not has(PA[f], '%.1f' % vals[i]):
      warn.append(('ont', name, f, vals[i]))
  if not has(PAREV[f], '%.1f' % TRANSFERS_PA[i]):
    warn.append(('transfers', f, TRANSFERS_PA[i]))
  if not has(CAP[f], '%.1f' % CAP_B[i]):
    warn.append(('cap', f, CAP_B[i]))
for w in warn:
  print('CHECK', w)

# --- arithmetic ---
def deflate(v, y, j):
  cpi = CPI_CA if j == 'ca' else CPI_ON
  return None if v is None else v * cpi[BASE] / cpi[y]
def per_person(v, unit, y, j):
  pop = POP_CA if j == 'ca' else POP_ON
  if v is None:
    return None
  mult = 1e6 if unit == 'M' else 1e9
  return deflate(v, y, j) * mult / pop[y]
def growth(a, b):
  return (b / a - 1) * 100

def fmt(v, unit):
  if v is None:
    return '<abbr class="nil" title="No figure for this year">n/a</abbr>'
  if unit == 'M':
    s = '{:,.0f}'.format(v)
  elif unit == 'B':
    s = '{:,.1f}'.format(v)
  elif unit == '$':
    s = '{:,.0f}'.format(v)
  elif unit == '%':
    s = '{:+.1f}%'.format(v)
  return '&minus;' + s[1:] if s.startswith('-') else s

def pct(v):
  s = '{:+.1f}%'.format(v)
  return s.replace('-', '&minus;')

def row_cells(vals, fn):
  return ''.join('<td class="num">%s</td>' % fn(v, i) for i, v in enumerate(vals))

def year_head(first='$'):
  return '<tr><th>%s</th>%s</tr>' % (first, ''.join('<th class="num">%s</th>' % f for f in FY))

def wide_table(caption, lines, unit, j, mode):
  """mode: 'real' (same unit, 2025 dollars) or 'pp' (real dollars per person)."""
  out = ['<table>', '<caption>%s</caption>' % caption, '<thead>', year_head('Line'), '</thead>', '<tbody>']
  for name, vals in lines:
    if mode == 'real':
      cells = row_cells(vals, lambda v, i: fmt(deflate(v, CY[i], j), unit))
    else:
      cells = row_cells(vals, lambda v, i: fmt(per_person(v, unit, CY[i], j), '$'))
    out.append('<tr><td>%s</td>%s</tr>' % (name, cells))
  out += ['</tbody>', '</table>']
  return '\n'.join(out)

def summary_rows(lines, unit, j, i0=0, i1=9, label_years=None):
  out = []
  for name, vals in lines:
    a, b = vals[i0], vals[i1]
    ra, rb = deflate(a, CY[i0], j), deflate(b, CY[i1], j)
    pa, pb = per_person(a, unit, CY[i0], j), per_person(b, unit, CY[i1], j)
    yrs = label_years or ''
    out.append('<tr><td>%s%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td></tr>' % (
      name, yrs, fmt(a, unit), fmt(b, unit), pct(growth(a, b)), pct(growth(ra, rb)), fmt(pa, '$'), fmt(pb, '$'), pct(growth(pa, pb))))
    MOVERS.append((name, j, unit, a, b, growth(a, b), growth(ra, rb), growth(pa, pb), pa, pb, FY[i0], FY[i1]))
  return out

MOVERS = []
def summary_table(caption, unit_label, body_rows):
  head = ('<tr><th>Line</th><th class="num">Start, nominal (%s)</th><th class="num">2025-26, nominal (%s)</th>'
          '<th class="num">Nominal change</th><th class="num">Real change</th>'
          '<th class="num">Start, real per person (2025 $)</th><th class="num">2025-26, per person (2025 $)</th>'
          '<th class="num">Real per-person change</th></tr>') % (unit_label, unit_label)
  return '\n'.join(['<table>', '<caption>%s</caption>' % caption, '<thead>', head, '</thead>', '<tbody>'] + body_rows + ['</tbody>', '</table>'])

# --- deflator table ---
def deflator_table():
  out = ['<table>', '<caption>Deflators and population used on this page</caption>', '<thead>',
    '<tr><th>Fiscal year</th><th>Calendar year used</th><th class="num">CPI Canada (2002=100)</th><th class="num">CPI Ontario (2002=100)</th>'
    '<th class="num">Factor to 2025 dollars, Canada</th><th class="num">Factor to 2025 dollars, Ontario</th>'
    '<th class="num">Population July 1, Canada</th><th class="num">Population July 1, Ontario</th></tr>', '</thead>', '<tbody>']
  for f, y in zip(FY, CY):
    out.append('<tr><td>%s</td><td>%d</td><td class="num">%.1f</td><td class="num">%.1f</td><td class="num">%.4f</td><td class="num">%.4f</td><td class="num">%s</td><td class="num">%s</td></tr>' % (
      f, y, CPI_CA[y], CPI_ON[y], CPI_CA[BASE] / CPI_CA[y], CPI_ON[BASE] / CPI_ON[y], '{:,}'.format(POP_CA[y]), '{:,}'.format(POP_ON[y])))
  out += ['</tbody>', '</table>']
  return '\n'.join(out)

# --- federal tables ---
fed_lines = [(n, v) for n, v, _, _ in FED]
fed_total = FED[0][1]
def nominal_real_pp(name, vals, unit, j):
  out = ['<table>', '<caption>%s</caption>' % name, '<thead>',
    '<tr><th>Fiscal year</th><th class="num">Nominal (%s)</th><th class="num">Real, 2025 dollars (%s)</th><th class="num">Real per person (2025 $)</th></tr>' % (
      '$ millions' if unit == 'M' else '$ billions', '$ millions' if unit == 'M' else '$ billions'), '</thead>', '<tbody>']
  for i, f in enumerate(FY):
    v = vals[i]
    out.append('<tr><td>%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td></tr>' % (
      f, fmt(v, unit), fmt(deflate(v, CY[i], j), unit), fmt(per_person(v, unit, CY[i], j), '$')))
  out += ['</tbody>', '</table>']
  return '\n'.join(out)

T = {}
T['deflators'] = deflator_table()
T['fed_total'] = nominal_real_pp('Federal total expenses, 2016-17 to 2025-26, actual: nominal, real (2025 dollars, Canada CPI) and real per Canadian', fed_total, 'M', 'ca')
T['fed_real'] = wide_table('Federal expenses by category, real (millions of 2025 dollars, Canada CPI), actual', fed_lines, 'M', 'ca', 'real')
T['fed_pp'] = wide_table('Federal expenses by category, real dollars per Canadian (2025 dollars), actual', fed_lines, 'M', 'ca', 'pp')
T['fed_sum'] = summary_table('Federal expenses: ten-year change, 2016-17 to 2025-26 (actual)', '$ millions', summary_rows(fed_lines, 'M', 'ca'))

ont_lines = ONT
ont_total = ONT[8][1]
T['ont_total'] = nominal_real_pp('Ontario total expense, 2016-17 to 2025-26, actual: nominal, real (2025 dollars, Ontario CPI) and real per Ontarian', ont_total, 'B', 'on')
T['ont_real'] = wide_table('Ontario expense by sector, real (billions of 2025 dollars, Ontario CPI), actual', ont_lines, 'B', 'on', 'real')
T['ont_pp'] = wide_table('Ontario expense by sector, real dollars per Ontarian (2025 dollars), actual', ont_lines, 'B', 'on', 'pp')
rows = summary_rows(ont_lines, 'B', 'on')
rows += summary_rows([('Interest and other debt servicing, consistent basis', ON_INT_M)], 'M', 'on', 1, 9, ' (2017-18 start, $ millions)')
rows += summary_rows([('Total expense, consistent basis', [N, 154969, 162079, 165736, 182027, 183822, 200299, 209668, 226035, 236336])], 'M', 'on', 1, 9, ' (2017-18 start, $ millions)')
T['ont_sum'] = summary_table('Ontario expense: ten-year change, 2016-17 to 2025-26 (actual), with 2017-18 to 2025-26 for the lines whose 2016-17 figure is on an older basis', '$ billions unless stated', rows)

# transfers
tr_lines_b = [('Transfers from the Government of Canada (Ontario Public Accounts)', TRANSFERS_PA)]
T['tr_total'] = nominal_real_pp('Federal transfers recorded by Ontario, 2016-17 to 2025-26, actual: nominal, real (2025 dollars, Ontario CPI) and real per Ontarian', TRANSFERS_PA, 'B', 'on')
rows = summary_rows(tr_lines_b, 'B', 'on')
rows += summary_rows([('Major transfers to Ontario (CHT + CST + Equalization, Finance Canada)', MAJOR['tot']),
                      ('&nbsp;&nbsp;Canada Health Transfer to Ontario', MAJOR['cht']),
                      ('&nbsp;&nbsp;Canada Social Transfer to Ontario', MAJOR['cst'])], 'M', 'on', 2, 9, ' (2018-19 start, $ millions)')
T['tr_sum'] = summary_table('Federal money flowing to Ontario: change over the period, real figures use Ontario CPI and Ontario population', '$ billions unless stated', rows)
T['tr_pp'] = wide_table('Federal transfers to Ontario, real dollars per Ontarian (2025 dollars)', [
  ('Transfers from the Government of Canada (Ontario Public Accounts)', TRANSFERS_PA)], 'B', 'on', 'pp')
T['tr_pp_m'] = wide_table('Major transfers to Ontario, real dollars per Ontarian (2025 dollars)', [
  ('Major transfers total', MAJOR['tot']), ('Canada Health Transfer', MAJOR['cht']), ('Canada Social Transfer', MAJOR['cst'])], 'M', 'on', 'pp')

# deep dives
dd_on_b = [('Ontario health sector', ONT[0][1]), ('Ontario education sector', ONT[1][1]), ('Ontario postsecondary sector (note b)', ONT[2][1]),
           ('Ontario transportation and transit capital spending', CAP_B)]
dd_on_m = [('Ontario interest and other debt servicing (2016-17 old basis, note a)', ON_INT_M), ('Ontario Ministry of Transportation expense (note d)', MTO_M)]
dd_ca_m = [('Federal public debt charges', FED[12][1])]
rows = []
rows += summary_rows([('Ontario health sector', ONT[0][1])], 'B', 'on')
rows += summary_rows([('Canada Health Transfer to Ontario', MAJOR['cht'])], 'M', 'on', 2, 9, ' (2018-19 start, $ millions)')
rows += summary_rows([('Ontario education sector', ONT[1][1]), ('Ontario postsecondary sector (note b)', ONT[2][1])], 'B', 'on')
rows += summary_rows([('Federal public debt charges', FED[12][1])], 'M', 'ca', 0, 9, ' ($ millions, per Canadian)')
rows += summary_rows([('Ontario interest, consistent basis', ON_INT_M)], 'M', 'on', 1, 9, ' (2017-18 start, $ millions)')
rows += summary_rows([('Ontario Ministry of Transportation expense (note d)', MTO_M)], 'M', 'on', 0, 9, ' ($ millions)')
rows += summary_rows([('Ontario transportation and transit capital spending', CAP_B)], 'B', 'on')
T['dd_sum'] = summary_table('Deep-dive lines: change over the period (actual)', '$ billions unless stated', rows)
T['dd_pp'] = '\n'.join([
  wide_table('Deep-dive lines for Ontario, real dollars per Ontarian (2025 dollars)', dd_on_b, 'B', 'on', 'pp').replace('</tbody>\n</table>', ''),
  '\n'.join(wide_table('', dd_on_m, 'M', 'on', 'pp').split('<tbody>')[1].split('</tbody>')[0].strip().splitlines()),
  '<tr><td>Canada Health Transfer to Ontario</td>%s</tr>' % row_cells(MAJOR['cht'], lambda v, i: fmt(per_person(v, 'M', CY[i], 'on'), '$')),
  '</tbody>', '</table>'])
T['dd_pp_fed'] = wide_table('Federal public debt charges, real dollars per Canadian (2025 dollars)', dd_ca_m, 'M', 'ca', 'pp')
T['dd_real'] = '\n'.join([
  wide_table('Deep-dive lines, real (2025 dollars): Ontario lines with Ontario CPI, federal debt charges with Canada CPI', [(n + ' ($B)', v) for n, v in dd_on_b], 'B', 'on', 'real').replace('</tbody>\n</table>', ''),
  '\n'.join(wide_table('', [(n + ' ($M)', v) for n, v in dd_on_m + [('Canada Health Transfer to Ontario', MAJOR['cht'])]], 'M', 'on', 'real').split('<tbody>')[1].split('</tbody>')[0].strip().splitlines()),
  '\n'.join(wide_table('', [('Federal public debt charges ($M)', FED[12][1])], 'M', 'ca', 'real').split('<tbody>')[1].split('</tbody>')[0].strip().splitlines()),
  '</tbody>', '</table>'])


# shares of total (cents per dollar), first and last year
def shares_table():
  out = ['<table>', '<caption>Cents of every spending dollar, 2016-17 compared with 2025-26 (actual; a ratio, so the same in nominal and real terms)</caption>', '<thead>',
    '<tr><th>Line</th><th class="num">2016-17</th><th class="num">2025-26</th><th class="num">Change (cents)</th></tr>', '</thead>', '<tbody>',
    '<tr><th colspan="4">Federal (share of federal total expenses)</th></tr>']
  for n, v, _, top in FED[1:]:
    a, b = v[0] / fed_total[0] * 100, v[9] / fed_total[9] * 100
    out.append('<tr><td>%s</td><td class="num">%.1f</td><td class="num">%.1f</td><td class="num">%s</td></tr>' % (n, a, b, ('%+.1f' % (b - a)).replace('-', '&minus;')))
  out.append('<tr><th colspan="4">Ontario (share of Ontario total expense; 2016-17 total on the older basis, note a)</th></tr>')
  for n, v in ONT[:8]:
    a, b = v[0] / ont_total[0] * 100, v[9] / ont_total[9] * 100
    out.append('<tr><td>%s</td><td class="num">%.1f</td><td class="num">%.1f</td><td class="num">%s</td></tr>' % (n, a, b, ('%+.1f' % (b - a)).replace('-', '&minus;')))
  out += ['</tbody>', '</table>']
  return '\n'.join(out)
T['shares'] = shares_table()

ALIAS = dict(FRT7=FRT7, FRT10=FRT10, FRT11=FRT11, FRT12=FRT12, AFR=AFR, CPI=CPI, CPIN=CPIN, POP=POP, POPN=POPN, FES=FES, MFT=MFT, DEBTON2016=DEBT_ON_2016)
for f in FY:
  y = f[:4]
  ALIAS['PA' + y] = PA[f]; ALIAS['PAREV' + y] = PAREV[f]; ALIAS['MTO' + y] = MTO[f]; ALIAS['CAP' + y] = CAP[f]

# --- worked example numbers ---
a, b = fed_total[0], fed_total[9]
WE = dict(
  a='{:,}'.format(a), b='{:,}'.format(b), c16=CPI_CA[2016], c25=CPI_CA[2025], f16='%.4f' % (CPI_CA[2025] / CPI_CA[2016]),
  ra='{:,.0f}'.format(deflate(a, 2016, 'ca')), p16='{:,}'.format(POP_CA[2016]), p25='{:,}'.format(POP_CA[2025]),
  pa='{:,.0f}'.format(per_person(a, 'M', 2016, 'ca')), pb='{:,.0f}'.format(per_person(b, 'M', 2025, 'ca')),
  nom=pct(growth(a, b)), real=pct(growth(deflate(a, 2016, 'ca'), b)), pp=pct(growth(per_person(a, 'M', 2016, 'ca'), per_person(b, 'M', 2025, 'ca'))),
  nomx='%.4f' % (b / a), realx='%.4f' % (b / deflate(a, 2016, 'ca')), ppx='%.4f' % (per_person(b, 'M', 2025, 'ca') / per_person(a, 'M', 2016, 'ca')),
  cpig=pct(growth(CPI_CA[2016], CPI_CA[2025])), cpigo=pct(growth(CPI_ON[2016], CPI_ON[2025])),
  popg=pct(growth(POP_CA[2016], POP_CA[2025])), popgo=pct(growth(POP_ON[2016], POP_ON[2025])),
)


if len(sys.argv) > 2:
  tpl = open(sys.argv[2], encoding='utf-8').read()
  tpl = re.sub(r'\{T:(\w+)\}', lambda m: T[m.group(1)], tpl)
  tpl = re.sub(r'\{W:(\w+)\}', lambda m: str(WE[m.group(1)]), tpl)
  body = refs_in(tpl)
  # sources list
  items = []
  for f in REFS:
    s = open(os.path.join(SRC, f), encoding='utf-8').read()
    title = re.search(r'<title>(.*?)</title>', s, re.S).group(1).replace(' (local copy)', '').strip()
    meta = lambda k: re.search(r'<meta name="source:%s" content="([^"]*)"' % k, s).group(1)
    pub, mod = meta('published'), meta('modified')
    when = 'published %s' % pub if pub != 'Not stated' else 'publication date not stated'
    if mod and mod != pub and mod != 'Not stated':
      when += ', last updated %s' % mod
    items.append('  <li><a href="../sources/%s">%s</a>, %s, %s.</li>' % (f, title, meta('publisher'), when))
  body = body.replace('{SOURCES}', '\n'.join(items))
  # Adjacent tags with the same number (different sections of one source)
  # become [2a][2b] so they do not look like a repeat.
  one = re.compile(r'(<a class="ref" href="[^"]*">\[)(\d+)(\]</a>)')
  def relabel(run):
    parts = one.findall(run.group(0))
    nums = [p[1] for p in parts]
    seen, out = {}, []
    for pre, n, post in parts:
      if nums.count(n) > 1:
        seen[n] = seen.get(n, 0) + 1
        n += 'abcdefghij'[seen[n] - 1]
      out.append(pre + n + post)
    return ''.join(out)
  body = re.sub(r'(?:<a class="ref" href="[^"]*">\[\d+\]</a>){2,}', relabel, body)
  # House style: year ranges use a hyphen (2025-26), as on the other pages.
  body = re.sub(r'\b((?:19|20)\d{2})(?:&ndash;|\u2013)((?:19|20)?\d{2})\b', r'\1-\2', body)
  assert '\u2014' not in body  # house style: no em dashes
  open(OUT, 'w', encoding='utf-8').write(body)
  print('wrote', OUT, len(REFS), 'sources')
