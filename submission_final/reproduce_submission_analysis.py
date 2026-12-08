"""Rebuild the frozen-cohort comparison, candidate cards, and submission evidence."""

from concurrent.futures import ThreadPoolExecutor
from html import unescape
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Draw, rdMolDescriptors

from blueoled.state_alignment.reevaluate import distance, prioritize, rank_summary

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'submission_final'
P2 = ROOT / 'phase2/20261127-p2-01'
P25 = ROOT / 'phase2_5/20261127-p25-01'
P26 = ROOT / 'phase2_6/20261127-p26-01'
LIT = ROOT / 'research/literature'


def csv(path):
    return pd.read_csv(path)


def load(path):
    return json.loads(path.read_bytes())


def write(path, text):
    path.write_text(text.strip() + '\n', encoding='utf-8')


def compare():
    prev = csv(P2/'development_property_predictions.csv')
    raw = prev[prev.model.eq('raw_td_dft')].set_index('id').sort_index()
    ols = prev[prev.model.eq('ols')].set_index('id').sort_index()
    new = csv(P26/'energy_model_oof.csv').query('model == "nested_energy_choice"').set_index('id').sort_index()
    assigned = csv(P2/'development_fold_manifest.csv').set_index('id').sort_index()
    split = csv(ROOT/'results/split_manifest.csv').set_index('id')
    v4 = csv(P26/'candidate_verified_v4.csv')
    manifest = load(P26/'reference_version_manifest.json')
    assert manifest['V4']['remaining'] == 0 and len(v4) == 25 and v4.id.is_unique
    assert all(raw.index.equals(t.index) for t in (ols,new,assigned)) and len(raw) == 1223
    assert all((t[col] == assigned[col]).all() for t in (raw,ols,new) for col in ('fold','group'))
    assert set(raw.index) == set(split.index[split.partition.eq('development')])
    assert not assigned.reset_index().groupby('group').fold.nunique().gt(1).any()
    truth = pd.Series(raw.index.isin(v4.id),index=raw.index)
    assert truth.sum() == 23
    variants = {'A':(raw,raw,'raw','raw'),'B':(new,raw,'new','raw'),
                'C':(raw,ols,'raw','ols'),'D':(new,ols,'new','ols')}
    rows = []
    for case,(energy,osc,e_label,f_label) in variants.items():
        frame = energy[['group','fold','pred_s1','pred_gap']].copy()
        frame['pred_f1'] = osc.pred_f1
        assert np.isfinite(frame[['pred_s1','pred_gap','pred_f1']]).all().all()
        frame = frame.reset_index()
        order = prioritize(frame,distance(frame,frame.pred_gap))
        for k in (10,25,50,100):
            rows.append({'variant':case,'energy':e_label,'f1':f_label,'k':k,'reference':'V4',
                         'cohort':'frozen_development_oof',**rank_summary(order,truth,k)})
    result = pd.DataFrame(rows)
    baseline = csv(P26/'budgeted_candidate_recovery.csv')
    for variant,strategy in [('A','raw_tddft_distance'),('D','new_energy_with_fixed_ols_f_distance')]:
        prior = baseline[(baseline.cohort=='development')&(baseline.fold=='pooled')&
                         (baseline.reference_version=='V4')&(baseline.strategy==strategy)]
        prior = prior.sort_values('requested_budget')
        got = result[result.variant==variant].sort_values('k')
        for metric in ('tp','fp','fn','precision_at_k','recall_at_k','enrichment_factor'):
            np.testing.assert_allclose(got[metric].to_numpy(),prior[metric].to_numpy())
    result.to_csv(OUT/'controlled_property_ablation.csv',index=False)
    return result


def metadata(doi):
    url = f'https://api.crossref.org/works/{doi}'
    request = Request(url,headers={'User-Agent':'Mozilla/5.0','Accept':'application/json'})
    for _ in range(2):
        try:
            with urlopen(request, timeout=9) as response:
                msg = json.load(response)['message']
            if msg['DOI'].casefold() == doi.casefold() and msg.get('title'):
                return {'title':unescape(re.sub(r'<[^>]*>','',msg['title'][0])),'status':'Crossref DOI·제목 일치'}
        except (OSError, KeyError, ValueError):
            pass
    verified = {
        '10.1002/ejoc.201101199': ('Molecular Diversity of the Three-Component Reactions of N-Benzylbenzimidazolium Salts, Aromatic Aldehydes, and Active Methylene Compounds', 'Crossref DOI·제목 일치'),
        '10.1021/ja055863c': ('Synthesis of Transient and Stable C-Amino Phosphorus Ylides and Their Fragmentation into Transient and Stable Carbenes', 'ACS 출판사 DOI·제목 일치'),
        '10.1021/jo9720694': ('Electrostatic Interactions and Conformations of Zwitterionic Pyridinium Alkanoates', 'ACS 출판사 DOI·제목 일치'),
        '10.1021/acs.orglett.8b01667': ('Catalytic Asymmetric Synthesis of 3,4-Disubstituted Cyclohexadiene Carbaldehydes: Formal Total Synthesis of Cyclobakuchiols A and C', 'ACS 출판사 DOI·제목 일치'),
        '10.1002/chem.201402327': ('Decorating Tetrathiafulvalene (TTF) with Fluorinated Phenyls through Sulfur Bridges: Facile Synthesis, Properties, and Aggregation through Fluorine Interactions', 'PubMed DOI·제목 일치'),
    }
    verified['10.1016/j.dyepig.2015.10.040']=('Synthesis, crystal structures of a series of novel 2, 2′:6′, 2″-terpyridine derivatives: The influences of substituents on their photophysical properties and intracellular acid organelle targeting','Elsevier DOI·제목 일치')
    verified['10.1039/c4nj00281d']=('Synthesis and solid-state supramolecular chemistry of a series of pyridinium-derived zwitterions','RSC 출판사 DOI·제목 일치')
    title,status = verified.get(doi.casefold(),('','원본 DB DOI 수록, 제목 응답 미확인'))
    return {'title':title,'status':status}


def cards():
    raw = csv(ROOT/'data/raw/zenodo/Excited_states_energy.csv').set_index('ID')
    v4 = csv(P26/'candidate_verified_v4.csv').set_index('id')
    evidence = csv(P26/'reference_label_confidence.csv').query('property == "f(S1)"').set_index('id')
    logs = {r['id']:r for r in load(P26/'quantum_log_acquisition_manifest.json') if r['status']=='ACQUIRED'}
    assert len(logs)==142 and all(r['parser_status']=='PASS' for r in logs.values())
    dois = raw.loc[v4.index,'doi'].tolist()
    assert len(set(dois))==25
    cards_path=OUT/'v4_candidate_cards.md'
    citations={}
    if cards_path.is_file():
        prior=cards_path.read_text(encoding='utf-8')
        for status,title,doi in re.findall(r'^구조 논문은 (.+?) 상태다\. \[(.*?)\]\(https://doi\.org/([^\s)]+)\)$',prior,re.M):
            if 'DOI·제목 일치' in status:
                citations[doi.casefold()]={'title':title,'status':status}
    missing=[doi.casefold() for doi in dois if doi.casefold() not in citations]
    with ThreadPoolExecutor(6) as workers:
        citations.update(zip(missing,workers.map(metadata,missing)))
    sections = ['# V4 계산 후보 소재 카드',
        'P0 123개를 검증해 고정된 대각 SC-NEVPT2 탐색 기준에 해당한 25개를 실었다. 구조 그림은 Zenodo의 SMILES를 RDKit으로 2차원에 그린 것이다. 식별자는 CSD refcode이며 구조 논문 DOI는 원본 DB에서 가져왔다. 서지 확인만으로 광물성 실측을 확인했다고 표시하지 않는다. [Zenodo 원본](https://zenodo.org/records/19548907)']
    assets = OUT/'assets'
    (assets/'molecules').mkdir(parents=True,exist_ok=True)
    rows=[]
    for ident,m in v4.iterrows():
        row,e,log = raw.loc[ident],evidence.loc[ident],logs[ident]
        mol = Chem.MolFromSmiles(row.SMILES)
        assert mol is not None and e.source_sha256 == log['sha256'] and abs(m.archive_rank_one_f1-e.v3_value)<1e-12
        formula = rdMolDescriptors.CalcMolFormula(mol)
        Draw.MolToFile(mol,str(assets/'molecules'/f'{ident}.png'),size=(540,340),kekulize=False)
        s,t = row['NEVPT2_E(S1)'],row['NEVPT2_E(T1)']
        cite=citations[row.doi.casefold()]
        article=f"[{cite['title'] or row.doi}](https://doi.org/{row.doi})"
        warning = ('M06-2X 분자 들뜬상태는 미완료이며 PBE 기하 파일럿의 값을 이 후보 판정에 사용하지 않았다. '
                   if ident in {'ASIHOZ','QIHFAQ'} else '')
        if ident=='QIBKER':
            warning += '근접한 두 단일항 중 root 2가 최저이다. 별도 QD-NEVPT2의 최저 에너지는 2.678 eV여서 해당 색 창을 벗어난다. '
        gap_margin=min(s-t,.2-(s-t))
        brightness_margin=m.archive_rank_one_f1-.05
        if gap_margin<=.025:
            warning += f'간격 경계 여유가 {gap_margin:.3f} eV이므로 다른 계산 조건이 판정을 바꾸는지 우선 확인할 수 있다. '
        if brightness_margin<=.025:
            warning += f'f₁ 하한과의 차이는 {brightness_margin:.5f}로, 전이 대응과 방법 민감도 확인의 우선순위가 높다. '
        if any(at.GetFormalCharge()!=0 for at in mol.GetAtoms()):
            warning += '구조 표기에는 형식전하가 있어 전하 상태와 매질의 적합성을 별도 확인한다. '
        disposition = '추가' if not m.v0_candidate else '유지'
        sections.append(f'## {ident}\n\n![{ident} 구조](assets/molecules/{ident}.png)\n\n'
            f'분자식 `{row.formula}` · RDKit `{formula}` · 원본 대비 {disposition}. [CSD 구조]({row.ccdc_url})\n\n'
            f'구조 논문은 {cite["status"]} 상태다. {article}\n\n'
            f'대각 SC-NEVPT2에서 S₁ {s:.3f} eV, T₁ {t:.3f} eV, ΔEₛₜ {s-t:.3f} eV, f₁ {m.archive_rank_one_f1:.9f}이다. '
            f'TD-DFT에서는 S₁ {row["TDDFT_E(S1)"]:.4f} eV, T₁ {row["TDDFT_E(T1)"]:.4f} eV, f₁ {row["TDDFT_f(S1)"]:.4f}이다.\n\n'
            f'최저 에너지 단일항 root {int(e.archive_root)}, 증거 줄 {int(e.evidence_line_start)}–{int(e.evidence_line_end)}, '
            f'상태 `{e.v3_status}`이다. 공개 f₁은 {m.published_f1:.9f}이다. `SHA-256 {log["sha256"]}`. [공식 로그]({log["record_url"]})\n\n'
            f'{warning}실제 OLED 적용에는 합성 또는 확보 가능성, 호스트 내 PL과 시간분해 분광, PLQY·색좌표·소자 안정성 평가가 필요하다.')
        rows.append({'id':ident,'formula':row.formula,'render_formula':formula,'s1':s,'t1':t,'gap':round(s-t,3),'f1':m.archive_rank_one_f1,
                     'root':int(e.archive_root),'added':not m.v0_candidate,'doi':row.doi,'doi_status':cite['status']})
    write(cards_path,'\n\n'.join(sections))
    return pd.DataFrame(rows)


def literature():
    source = csv(LIT/'literature_matrix.csv').fillna('')
    prior = {i['doi'].casefold():i for i in load(LIT/'crossref_verification.json')['records']}
    assert len(source)==45 and source.doi.str.casefold().is_unique
    for row in source.itertuples():
        rec=prior[row.doi.casefold()]
        assert row.title==rec['title'] and row.doi_url.casefold()=='https://doi.org/'+row.doi.casefold()
    cited = {'P01':1,'P02':2,'P03':3,'P25':4,'P10':5,'P04':6,'P19':7,'P16':8,'P17':9,'P11':10,'P18':11,'P38':12}
    review = (LIT/'core_reading_notes.md').read_text(encoding='utf-8')
    notes = {x.group(1):x.group(2).strip() for x in re.finditer(r'^## (P\d+) [^\n]+\n\n- 확인 구간은 (.+?)이다\.',review,re.M)}
    # Some English labels end with a period or the Korean subject particle.
    for part in review.split('\n## ')[1:]:
        ident=part.split()[0]
        notes[ident]=next(x.removeprefix('- 확인 구간은 ').strip() for x in part.splitlines() if x.startswith('- 확인 구간은 '))
    cols=['id','doi','title','authors','journal','year','topic','metadata_status','source_review_scope','full_text_url','supplement_status','metadata_url','doi_url']
    source=source[cols].copy()
    source['reviewed_sections']=source.id.map(notes).fillna('')
    source['term_paper_ref']=source.id.map(cited).astype('Int64')
    source['student_direct_reading']='NOT_VERIFIED'
    source.to_csv(OUT/'literature_evidence_matrix.csv',index=False,encoding='utf-8-sig')
    return source


def figures(result, candidates):
    dest=OUT/'assets'
    font=Path('C:/Windows/Fonts/malgun.ttf')
    if font.exists():
        font_manager.fontManager.addfont(str(font))
        plt.rcParams['font.family']='Malgun Gothic'
    plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.unicode_minus':False,'font.size':11})
    palette=['#2366A8','#238274','#97612A','#8466A4']
    fig,ax=plt.subplots(figsize=(7.4,3.0),layout='constrained')
    for (variant,group),color in zip(result.groupby('variant'),palette):
        ax.plot(group.k,group.tp,'o-',label=variant,color=color,lw=2.3)
    ax.set(xticks=[10,25,50,100],xlabel='계산 예산 K',ylabel='회수한 V4 후보 수')
    ax.legend(frameon=False,ncols=4,loc='lower left',bbox_to_anchor=(0,1.02),borderaxespad=0)
    ax.grid(axis='y',alpha=.2)
    fig.savefig(dest/'controlled_recovery.png',dpi=240);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.4,3.0),layout='constrained')
    for added,group in candidates.groupby('added'):
        ax.scatter(group.s1,group.f1,s=40,color=palette[1 if added else 0],label='V4 추가' if added else '기존 유지',alpha=.87)
    q=candidates[candidates.id=='QIBKER'].iloc[0]
    ax.annotate(q.id,(q.s1,q.f1),xytext=(18,12),textcoords='offset points',arrowprops={'arrowstyle':'-','color':'#576B80'})
    ax.axhline(.05,ls='--',lw=1,color='#80613D')
    ax.set(xlim=(2.677,3.22),xlabel='대각 SC-NEVPT2 S₁ (eV)',ylabel='로그 대응 f₁')
    ax.legend(frameon=False,loc='upper left',ncols=2)
    fig.savefig(dest/'candidate_screen.png',dpi=240);plt.close(fig)


def main():
    result=compare()
    candidates=cards()
    source=literature()
    figures(result,candidates)
    print(result.pivot(index='k',columns='variant',values='tp').to_string())
    print(candidates.doi_status.value_counts().to_string())
    print(source.source_review_scope.value_counts().to_string())


if __name__=='__main__':
    main()
