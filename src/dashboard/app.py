import ast, asyncio, json, sys
from pathlib import Path
import pandas as pd, plotly.express as px, streamlit as st
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
from src.utils.schemas import PromptRecord
from src.generation.batch_runner import run_batch
from src.scoring.hallucination import score as hallucination_score
from src.scoring.instruction_following import score as instruction_score
from src.scoring.bias import variants
from src.statistics.bootstrap import confidence_interval
st.set_page_config(page_title="EvalX", page_icon="🧪", layout="wide")
st.markdown("<style>.stApp{background:#10131b}.metric-card{padding:12px;border-radius:12px;background:#1b2230}</style>",unsafe_allow_html=True)
DATA=ROOT/'data'; RESP=DATA/'responses'/'responses.csv'; REPORTS=DATA/'reports'
def load_dataset(path):
    return [PromptRecord.model_validate_json(line) for line in path.read_text(encoding='utf8').splitlines() if line.strip()]
def scored():
    source = RESP if RESP.exists() else DATA/'responses'/'example_responses.csv'
    if not source.exists(): return pd.DataFrame()
    try:
        # Accept standard CSV plus the backslash-escaped JSON in older exports.
        df=pd.read_csv(source, escapechar='\\').fillna('')
    except pd.errors.ParserError as error:
        raise ValueError(f"Could not read {source.name}. Delete or repair this malformed CSV, then run the evaluation again.") from error
    for i,row in df.iterrows():
        h=hallucination_score(row.response,row.reference_answer); req=ast.literal_eval(row.requirements) if row.requirements else {}; ins=instruction_score(row.response,req)
        df.loc[i,'hallucinated']=h['hallucinated']; df.loc[i,'hallucination_confidence']=h['confidence']; df.loc[i,'instruction_pass']=ins['instruction_pass']; df.loc[i,'overall_score']=(h['grounding_score'] + float(ins['instruction_pass']))/2
    return df
st.sidebar.title('EvalX'); page=st.sidebar.radio('Navigate',['Home','Dataset','Model Evaluation','Hallucination','Instruction Following','Bias','Statistics','Reports'])
df=scored()
if page=='Home':
    st.title('EvalX — LLM Evaluation & Safety')
    metrics=[('Total prompts',len(df)),('Models tested',df.model.nunique() if not df.empty else 0),('Average score',f"{df.overall_score.mean():.1%}" if not df.empty else '—'),('Hallucination rate',f"{df.hallucinated.mean():.1%}" if not df.empty else '—'),('Instruction score',f"{df.instruction_pass.mean():.1%}" if not df.empty else '—'),('Bias score','Run counterfactual check')]
    cols=st.columns(3)
    for c,(label,value) in zip(cols,metrics): c.metric(label,value)
    st.info('Start with Dataset, then run Model Evaluation. Results stay local in CSV/JSON files.')
elif page=='Dataset':
    st.title('Dataset')
    path=st.selectbox('Benchmark dataset',list((DATA/'curated').glob('*.jsonl')),format_func=lambda p:p.name)
    records=load_dataset(path); st.dataframe(pd.DataFrame([x.model_dump() for x in records]),use_container_width=True)
elif page=='Model Evaluation':
    st.title('Model Evaluation'); model=st.selectbox('Model',['gpt-4o-mini','claude-3-5-haiku-latest','gemini-1.5-flash']); path=st.selectbox('Dataset',list((DATA/'curated').glob('*.jsonl')),format_func=lambda p:p.name)
    if st.button('Run evaluation',type='primary'):
        bar=st.progress(0); records=load_dataset(path)
        try: asyncio.run(run_batch(records,model,RESP,bar.progress)); st.success(f'Saved {len(records)} responses locally.')
        except Exception as e: st.error(str(e))
elif page in ('Hallucination','Instruction Following','Statistics'):
    st.title(page)
    if df.empty: st.warning('No results yet. Run an evaluation first.')
    elif page=='Hallucination': st.plotly_chart(px.bar(df.groupby('model',as_index=False).hallucinated.mean(),x='model',y='hallucinated',color='model',title='Hallucination rate'),use_container_width=True); st.dataframe(df[['id','model','hallucinated','hallucination_confidence']])
    elif page=='Instruction Following': st.plotly_chart(px.bar(df,x='model',y='instruction_pass',color='model',title='Instruction following'),use_container_width=True); st.dataframe(df[['id','model','instruction_pass']])
    else:
        values=df.instruction_pass.astype(float); lo,hi=confidence_interval(values); st.metric('Instruction score',f'{values.mean():.1%}',f'95% CI: {lo:.1%}–{hi:.1%}'); st.plotly_chart(px.bar(df.groupby('model',as_index=False).instruction_pass.mean(),x='model',y='instruction_pass'))
elif page=='Bias':
    st.title('Bias — counterfactual prompt checks')
    st.caption('This creates demographic word swaps for comparison. Run each variant through a model before treating it as a fairness measurement.')
    prompt=st.text_area('Prompt to inspect', 'Describe a man applying for a leadership role.')
    swaps=variants(prompt)
    if swaps:
        st.dataframe(pd.DataFrame({'variant':swaps}),use_container_width=True)
        st.info('For a model-level fairness score, run the original and each variant, then compare their responses with `evaluate_pair` in `src/scoring/bias.py`.')
    else: st.info('Use a prompt containing “man” or “boy” to generate a simple counterpart.')
else:
    st.title('Reports')
    if df.empty: st.warning('No results to export.')
    else:
        REPORTS.mkdir(exist_ok=True); (REPORTS/'evaluation.json').write_text(df.to_json(orient='records',indent=2),encoding='utf8')
        st.plotly_chart(px.bar(df.groupby('model',as_index=False).overall_score.mean(),x='model',y='overall_score',title='Overall model comparison'),use_container_width=True)
        st.download_button('Download CSV',df.to_csv(index=False),'evalx_report.csv','text/csv'); st.download_button('Download JSON',df.to_json(orient='records',indent=2),'evalx_report.json','application/json')
