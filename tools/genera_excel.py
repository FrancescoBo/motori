#!/usr/bin/env python3
"""Crea o aggiorna il calendario editoriale in Excel (che resta fuori dal repository).

Uso:  python3 tools/genera_excel.py ../calendario-editoriale-motori.xlsx 2027-03-14 2027-04-30
Se il file esiste gia', le colonne gialle (scelte, formato, Intanto, stato, note) e il foglio Risultati vengono conservati.
"""
import collections, datetime as dt, os, sys
from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from comune import *

GIALLO, TESTA, CHIARO = PatternFill('solid', fgColor='FFF6CC'), PatternFill('solid', fgColor='1B1D21'), PatternFill('solid', fgColor='F1F0EC')
BASE, BOLD, BIANCO = Font(name='Arial', size=10), Font(name='Arial', size=10, bold=True), Font(name='Arial', size=10, bold=True, color='FFFFFF')
RIGA = Border(bottom=Side(style='thin', color='D8D6CF'))
SETT = ['lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica']
INTANTO = ['Cronaca', 'Politica', 'Cinema', 'Musica', 'Televisione', 'Costume e prezzi', 'Scienza e tecnica', 'Altri sport', 'Mondo']
STATO = ['Idea', 'Scelto', 'Scritto', 'Approvato', 'Programmato', 'Uscito']
P, S = persone(), squadre()


def testata(ws, r, nomi, larg):
    for i, (n, w) in enumerate(zip(nomi, larg), 1):
        c = ws.cell(r, i, n); c.font, c.fill, c.alignment = BIANCO, TESTA, Alignment(vertical='center', wrap_text=True)
        ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[r].height = 32


def riga(ws, r, vals, gialle=()):
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v); c.font, c.border, c.alignment = BASE, RIGA, Alignment(vertical='top', wrap_text=True)
        if i in gialle: c.fill = GIALLO


def main(dest, dal, al):
    dal, al = dt.date.fromisoformat(dal), dt.date.fromisoformat(al)
    F = [f for f in fatti() if f['stato'] != 'Scartato']
    usciti = {p['id'] for p in leggi('data/pubblicati.json')}
    per_g = collections.defaultdict(list)
    for f in F:
        per_g[f['data'][5:]].append(f)
    chi = lambda f: next((f"{P[i]['nome']} {P[i]['cognome']}" for i in f['protagonisti'] if i in P), '')
    sq = lambda f: next((S[i]['nome'] for i in f['protagonisti'] if i in S), '')
    voto = lambda f: (f['forza'], f['stato'] == 'Verificato', bool(f['italiano']), f.get('peso', [0, 20, 50, 90][f['forza']]))
    giorni = [dal + dt.timedelta(i) for i in range((al - dal).days + 1)]
    cand = {g: sorted((f for f in per_g[g.strftime('%m-%d')] if f['id'] not in usciti), key=voto, reverse=True)[:6] for g in giorni}

    vecchi, ris = {}, []
    if os.path.exists(dest):
        w = load_workbook(dest)
        for r in w['Calendario'].iter_rows(min_row=5, values_only=True):
            if r[0]: vecchi[r[0].date() if hasattr(r[0], 'date') else r[0]] = {'id': r[2], 'formato': r[12], 'intanto': r[13], 'tema': r[14], 'stato': r[15], 'note': r[18]}
        ris = [[c for c in r] for r in w['Risultati'].iter_rows(min_row=5, values_only=True) if r[0]]

    def anniv(x, g):  # anniversari tondi: bonus nella proposta
        n = g.year - int(x['data'][:4])
        return 6 if n == 100 else 3 if n in (1, 50, 75) else 2 if n in (10, 20, 25, 30, 40, 60, 70, 80, 90, 125) else 0

    # proposta automatica: solo per i giorni senza scelta
    scelte, ult, decp, lutto, ultimi = {}, {}, None, None, []
    for g in giorni:
        v = vecchi.get(g)
        if v and v['id']:
            f = next((x for x in F if x['id'] == v['id']), None)
        else:
            def costo(x):
                y = ult.get(chi(x))
                return ((3 if (int(x['data'][:4]) // 10) == decp else 0) + (4 if y and (g - y).days < 10 else 0) + (4 if x['tono'] == 'Lutto' and lutto and (g - lutto).days < 7 else 0)
                        + (1 if x['tono'] == 'Lutto' else 0) + (2 if x['tipo'] in ('Nascita', 'Morte') else 0) + (2.5 if x['ambito'] != 'F1' and ultimi[-1:] not in ([], ['F1']) else 0) + (3 if x['ambito'] == 'Moto' and 'Moto' in ultimi[-6:] else 0) - (2 if x['ambito'] != 'F1' and ultimi[-2:] == ['F1', 'F1'] else 0)
                        - anniv(x, g) + (1.5 if x['data'] >= '2018' else 0) - (1 if x['stato'] == 'Verificato' else 0) + (6 if x['stato'] == 'Da rivedere' else 0) - 2 * x['forza'] - (1.2 if x['italiano'] else 0) - x.get('peso', 50) / 100)
            buoni = [x for x in cand[g] if x['forza'] >= 2]
            f = min(buoni, key=costo) if buoni else None
        scelte[g] = f
        decp = int(f['data'][:4]) // 10 if f else None
        if f:
            ult[chi(f)] = g; ultimi.append(f['ambito'])
            if f['tono'] == 'Lutto': lutto = g
    caro = set()
    for k in sorted({(g - dal).days // 7 for g in giorni}):
        sett = [g for g in giorni if (g - dal).days // 7 == k and scelte[g] and scelte[g]['forza'] == 3 and scelte[g]['tono'] != 'Lutto']
        sett.sort(key=lambda g: voto(scelte[g]), reverse=True)
        pre = []
        for g in sett:
            if len(pre) < 2 and all(abs((g - x).days) > 1 for x in pre + sorted(caro)): pre.append(g)
        caro |= set(pre)

    wb = Workbook()
    # --- Istruzioni ---
    ws = wb.active; ws.title = 'Istruzioni'; ws.sheet_view.showGridLines = False
    ws.column_dimensions['A'].width, ws.column_dimensions['B'].width = 20, 100
    testi = [('Calendario editoriale: pagina motori', None),
             ('Generato il', dt.date.today().strftime('%d/%m/%Y') + ', da tools/genera_excel.py'), ('Che cosa compili', 'Solo le celle gialle. Il resto si aggiorna da solo.'),
             ('Calendario', 'Nella colonna «Fatto scelto» apri il menu: trovi i candidati di quel giorno. Puoi anche incollare un altro id preso dalla pagina o dal foglio Archivio. Titolo, anno, protagonista e gli altri dati compaiono da soli.'),
             ('Proposta iniziale', 'I fatti già inseriti sono una proposta automatica, che alterna ambiti, epoche e protagonisti. Gli anniversari tondi hanno la precedenza (colonna «Anni fa» nel foglio Candidati, in grassetto).'),
             ('Candidati', 'Fino a 6 fatti per giorno, dal più forte. Forza 3 = da carosello, 2 = da post breve, 1 = di riserva.'),
             ('Equilibrio', 'Conta i post del periodo indicato e li confronta con gli obiettivi. Gli obiettivi e le date in giallo si possono cambiare.'),
             ('Risultati', 'Una riga per post e per social dopo l\'uscita. Il tasso è interazioni diviso visualizzazioni.'),
             ('Esempio di riga', '15/03/2027 | 2026-03-15-gp-china | Carosello | Intanto: un fatto di marzo 2026 | Cronaca | Scelto'),
             ('Dove tenerlo', 'Non caricare questo file su GitHub: il repository è pubblico e mostrerebbe i post prima dell\'uscita.')]
    for i, (a, b) in enumerate(testi, 1):
        ws.cell(i, 1, a).font = Font(name='Arial', size=14, bold=True) if i == 1 else BOLD
        c = ws.cell(i, 2, b); c.font, c.alignment = BASE, Alignment(wrap_text=True, vertical='top'); ws.cell(i, 1).alignment = Alignment(vertical='top')
    ws['B3'].fill = GIALLO

    # --- Archivio e Candidati ---
    wa = wb.create_sheet('Archivio')
    testata(wa, 1, ['ID', 'Titolo', 'Anno', 'Ambito', 'Tipo', 'Protagonista', 'Squadra o marca', 'Italiano', 'Tono', 'Forza', 'Stato', 'Testo', 'Avviso o note', 'Fonti'],
            [38, 46, 8, 14, 13, 24, 20, 18, 12, 8, 13, 80, 50, 60])
    for i, f in enumerate(F, 2):
        riga(wa, i, [f['id'], f['titolo'], int(f['data'][:4]), f['ambito'], f['tipo'], chi(f), sq(f), ', '.join(f['italiano']) or 'No', f['tono'], f['forza'], f['stato'], f['cosa'],
                     ' '.join(x for x in (f.get('avviso'), f.get('note')) if x), '\n'.join(s['url'] for s in f['fonti'])])
    wa.freeze_panes = 'C2'; nA = len(F) + 1; wa.auto_filter.ref = f'A1:N{nA}'
    wk = wb.create_sheet('Candidati')
    testata(wk, 1, ['Uscita', 'N.', 'ID', 'Titolo', 'Anno', 'Ambito', 'Tipo', 'Italiano', 'Tono', 'Forza', 'Stato', 'Anni fa', 'Testo'], [12, 6, 38, 46, 8, 14, 13, 18, 12, 8, 13, 9, 90])
    r, zona = 2, {}
    for g in giorni:
        a = r
        for n, f in enumerate(cand[g], 1):
            riga(wk, r, [g, n, f['id'], f['titolo'], int(f['data'][:4]), f['ambito'], f['tipo'], ', '.join(f['italiano']) or 'No', f['tono'], f['forza'], f['stato'], g.year - int(f['data'][:4]), f['cosa']])
            if anniv(f, g): wk.cell(r, 12).font = BOLD
            wk.cell(r, 1).number_format = 'DD/MM/YYYY'
            if (g - dal).days % 2:
                for c in range(1, 14): wk.cell(r, c).fill = CHIARO
            r += 1
        zona[g] = (a, r - 1) if r > a else None
    wk.freeze_panes = 'D2'; wk.auto_filter.ref = f'A1:M{r - 1}'

    # --- Calendario ---
    wc = wb.create_sheet('Calendario', 1)
    wc['A1'] = 'Calendario'; wc['A1'].font = Font(name='Arial', size=14, bold=True)
    wc['A2'] = 'Compila solo le celle gialle. Le scelte presenti sono una proposta automatica da rivedere.'; wc['A2'].font = BASE
    H = ['Uscita', 'Giorno', 'Fatto scelto', 'Titolo', 'Anno', 'Decennio', 'Ambito', 'Tipo', 'Protagonista', 'Squadra o marca', 'Italiano', 'Tono', 'Formato', 'Intanto', 'Tema Intanto', 'Stato', 'Verifica', 'Controllo', 'Note']
    testata(wc, 4, H, [12, 12, 36, 42, 8, 10, 13, 12, 22, 18, 16, 11, 13, 36, 17, 14, 13, 30, 36])
    ix = lambda col, r: f'=IF($C{r}="","",IFERROR(INDEX(Archivio!${col}$2:${col}${nA},MATCH($C{r},Archivio!$A$2:$A${nA},0)),"id non trovato"))'
    R0 = 5; R1 = R0 + len(giorni) - 1
    for r, g in enumerate(giorni, R0):
        v, f = vecchi.get(g, {}), scelte[g]
        ini, prima = max(R0, r - 9), r > R0
        ctrl = f'=IF($C{r}="","Da scegliere",' + ('TRIM(' + f'IF(AND(ISNUMBER(F{r}),F{r}=F{r-1}),"Decennio uguale a ieri. ","")&IF(AND(I{r}<>"",COUNTIF(I${ini}:I{r-1},I{r})>0),"Protagonista già usato. ","")&IF(AND(L{r}="Lutto",COUNTIF(L${max(R0, r-6)}:L{r-1},"Lutto")>0),"Secondo lutto in 7 giorni.",""))' if prima else '""') + ')'
        riga(wc, r, [g, SETT[g.weekday()], f['id'] if f else None, ix('B', r), ix('C', r), f'=IF(ISNUMBER(E{r}),INT(E{r}/10)*10,"")', ix('D', r), ix('E', r), ix('F', r) + '&""', ix('G', r) + '&""', ix('H', r), ix('I', r),
                     v.get('formato') or (('Carosello' if g in caro else 'Post breve') if f else None), v.get('intanto'), v.get('tema'), v.get('stato') or 'Idea', ix('K', r), ctrl, v.get('note')], (3, 13, 14, 15, 16, 19))
        wc.cell(r, 1).number_format = 'DD/MM/YYYY'
        if g.weekday() == 6: wc.cell(r, 2).font = BOLD
        if zona[g]:
            d = DataValidation(type='list', formula1=f'Candidati!$C${zona[g][0]}:$C${zona[g][1]}', allow_blank=True, showErrorMessage=False); wc.add_data_validation(d); d.add(f'C{r}')
    for col, val in (('M', ['Carosello', 'Post breve', 'Reel']), ('O', INTANTO), ('P', STATO)):
        d = DataValidation(type='list', formula1='"' + ','.join(val) + '"', allow_blank=True); wc.add_data_validation(d); d.add(f'{col}{R0}:{col}{R1}')
    rosso, verde = PatternFill('solid', bgColor='F6D3CE'), PatternFill('solid', bgColor='D5EBD8')
    wc.conditional_formatting.add(f'R{R0}:R{R1}', FormulaRule(formula=[f'LEN(R{R0})>0'], fill=rosso))
    wc.conditional_formatting.add(f'Q{R0}:Q{R1}', CellIsRule(operator='equal', formula=['"Verificato"'], fill=verde))
    wc.freeze_panes = 'E5'; wc.auto_filter.ref = f'A4:S{R1}'

    # --- Equilibrio ---
    we = wb.create_sheet('Equilibrio', 2)
    for c, w in zip('ABCDEFGHIJ', (26, 10, 10, 13, 4, 22, 10, 4, 26, 10)): we.column_dimensions[c].width = w
    we['A1'] = 'Equilibrio'; we['A1'].font = Font(name='Arial', size=14, bold=True)
    for a, l, v in (('A2', 'Dal', dal), ('A3', 'Al', min(al, dal + dt.timedelta(29)))):
        we[a] = l; we[a].font = BASE; b = we['B' + a[1]]; b.value, b.number_format, b.fill, b.font = v, 'DD/MM/YYYY', GIALLO, BASE
    we.column_dimensions['B'].width = 13
    per = f'Calendario!$A${R0}:$A${R1},">="&$B$2,Calendario!$A${R0}:$A${R1},"<="&$B$3'
    cnt = lambda col, crit: f'=COUNTIFS({per},Calendario!${col}${R0}:${col}${R1},{crit})'
    we['A4'] = 'Post scelti'; we['A4'].font = BOLD; we['B4'] = cnt('C', '"?*"'); we['B4'].font = BOLD

    def blocco(c0, r, tit, voci, col, quota=None):
        k = ord(c0) - 64
        for j, h in enumerate([tit, 'Post'] + (['Quota', 'Obiettivo'] if quota else [])):
            x = we.cell(r, k + j, h); x.font, x.fill = BIANCO, TESTA
        for i, v in enumerate(voci, 1):
            a = we.cell(r + i, k, v); a.font, a.border = BASE, RIGA; a.alignment = Alignment(horizontal='left')
            b = we.cell(r + i, k + 1, cnt(col, f'${c0}{r+i}')); b.font, b.border = BASE, RIGA
            if quota:
                q = we.cell(r + i, k + 2, f'=IF($B$4=0,0,{L(k+1)}{r+i}/$B$4)'); q.number_format, q.font, q.border = '0%', BASE, RIGA
                t = we.cell(r + i, k + 3, quota[i - 1]); t.number_format, t.font, t.border, t.fill = '0%', BASE, RIGA, GIALLO
        return r + len(voci) + 2
    n = blocco('A', 6, 'Ambito', AMBITI, 'G', [.70, .12, .04, .05, .04, .02, .03])
    n = blocco('A', n, 'Formato', ['Carosello', 'Post breve', 'Reel'], 'M')
    n = blocco('A', n, 'Tono', TONI, 'L')
    blocco('A', n, 'Tema Intanto', INTANTO, 'O')
    m = blocco('F', 6, 'Decennio', list(range(1890, 2030, 10)), 'F')
    blocco('F', m, 'Senza legame italiano', ['No'], 'K')
    nomi = [k for k, _ in collections.Counter(chi(f) for g in giorni for f in cand[g] if f['forza'] >= 2 and chi(f)).most_common(30)]
    blocco('I', 6, 'Protagonista', sorted(nomi), 'I')
    we['A5'] = 'Gli obiettivi per ambito sono una proposta di partenza: si cambiano nelle celle gialle.'; we['A5'].font = Font(name='Arial', size=9, italic=True)
    we.conditional_formatting.add('J7:J40', CellIsRule(operator='greaterThan', formula=['2'], fill=rosso))

    # --- Risultati ---
    wr = wb.create_sheet('Risultati', 4)
    wr['A1'] = 'Risultati'; wr['A1'].font = Font(name='Arial', size=14, bold=True)
    wr['A2'] = 'Una riga per post e per social, a 7 giorni dall\'uscita. Compila le celle gialle.'; wr['A2'].font = BASE
    testata(wr, 4, ['Uscita', 'Social', 'Visualizzazioni', 'Mi piace', 'Commenti', 'Condivisioni', 'Salvataggi', 'Nuovi follower', 'Titolo', 'Formato', 'Ambito', 'Tasso di interazione'], [12, 13, 15, 10, 11, 13, 12, 12, 44, 13, 13, 14])
    for r in range(5, 205):
        v = (ris[r - 5][:8] if r - 5 < len(ris) else [None] * 8)
        lk = lambda c: f'=IF($A{r}="","",IFERROR(INDEX(Calendario!${c}${R0}:${c}${R1},MATCH($A{r},Calendario!$A${R0}:$A${R1},0)),""))'
        riga(wr, r, v + [lk('D'), lk('M'), lk('G'), f'=IF(N(C{r})=0,"",SUM(D{r}:G{r})/C{r})'], range(1, 9))
        wr.cell(r, 1).number_format, wr.cell(r, 12).number_format = 'DD/MM/YYYY', '0.0%'
    d = DataValidation(type='list', formula1='"Instagram,Facebook"', allow_blank=True); wr.add_data_validation(d); d.add('B5:B204'); wr.freeze_panes = 'A5'
    wb.active = 1
    for s in wb: s.sheet_view.tabSelected = s.title == 'Calendario'
    wb.save(dest)
    print(f"{dest}: {len(giorni)} giorni, {sum(1 for f in scelte.values() if f)} con una scelta, {len(caro)} caroselli proposti")


if __name__ == '__main__':
    if len(sys.argv) != 4: sys.exit(__doc__)
    main(*sys.argv[1:])
