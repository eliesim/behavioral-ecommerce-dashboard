"""Read-only exploration: all filtered KPI are computed from the raw snapshot."""
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from src.data import ROOT,load
from src.analysis import kpi,segments

st.set_page_config(page_title='Behavioral Data Lab',page_icon='◉',layout='wide')
@st.cache_data
def data(): return load()
df=data()
english=st.sidebar.selectbox('Langue / Language',['Français','English'],key='language')=='English'
def tr(fr,en): return en if english else fr
st.title('Behavioral E-commerce Analytics')
st.caption(tr('UCI 468 · Sessions observées · Associations, sans preuve causale','UCI 468 · Observational sessions · Associations, no causal evidence'))
# Stable bilingual widget labels keep selection identity when language changes.
vis=st.sidebar.multiselect('Type de visiteur / Visitor type',sorted(df.VisitorType.unique()),default=sorted(df.VisitorType.unique()),key='visitors')
months=st.sidebar.multiselect('Mois observés / Observed months',sorted(df.Month.unique()),default=sorted(df.Month.unique()),key='months')
weekend=st.sidebar.selectbox('Week-end / Weekend',['All','True','False'],key='weekend')
filtered=df[df.VisitorType.isin(vis)&df.Month.isin(months)]
if weekend!='All': filtered=filtered[filtered.Weekend.eq(weekend=='True')]
if filtered.empty:
    st.info(tr('Aucune session pour ces filtres.','No sessions match these filters.')); st.stop()
k=kpi(filtered)
a,b,c=st.columns(3)
a.metric('Sessions',f"{k['sessions']:,}"); b.metric(tr('Sessions avec achat','Purchasing sessions'),f"{k['purchases']:,}"); c.metric('Conversion',f"{k['conversion']:.2%}")
st.caption(f"{tr('IC Wilson à 95 %','95% Wilson CI')}: {k['ci_low']:.2%} – {k['ci_high']:.2%}")
tabs=st.tabs([tr('Vue générale','Overview'),tr('Comportements','Behavior'),tr('Statistiques','Statistics'),tr('Décisions à tester','Experiments')])
with tabs[0]:
    by=segments(filtered,'VisitorType')
    fig=px.bar(by,x='VisitorType',y='conversion',color='VisitorType',error_y=by.ci_high-by.conversion,error_y_minus=by.conversion-by.ci_low,hover_data=['sessions','purchases'])
    fig.update_layout(yaxis_tickformat='.0%',showlegend=False)
    st.plotly_chart(fig,use_container_width=True)
    st.dataframe(by,use_container_width=True)
    st.download_button(tr('Exporter la sélection CSV','Download filtered CSV'),filtered.to_csv(index=False).encode(),'sessions.csv','text/csv')
with tabs[1]:
    by=segments(filtered,'Month')
    order=['Jan','Feb','Mar','Apr','May','June','Jul','Aug','Sep','Oct','Nov','Dec']
    fig=px.bar(by,x='Month',y='conversion',hover_data=['sessions'],category_orders={'Month':order})
    fig.update_layout(yaxis_tickformat='.0%'); st.plotly_chart(fig,use_container_width=True)
    sample=filtered.assign(Purchase=filtered.Revenue.astype(str))
    fig=px.box(sample,x='Purchase',y='ProductRelated_Duration',log_y=True)
    st.plotly_chart(fig,use_container_width=True)
    st.caption(tr('Durée finale de session : descriptive uniquement. Zéros absents de l’échelle logarithmique.','Final session duration: descriptive only. Zeros omitted on logarithmic scale.'))
with tabs[2]:
    st.info(tr('Résultats fixes de l’étude complète, indépendants des filtres. Aucun nouveau test automatique par sous-groupe.','Fixed full-study results, independent of filters. No automatic subgroup testing.'))
    results=json.loads((ROOT/'reports/results.json').read_text())
    stats=pd.read_csv(ROOT/'reports/chi_square.csv')
    st.dataframe(stats[['variable','chi2','p_holm','cramers_v','min_expected']].style.format({'chi2':'{:.2f}','p_holm':'{:.3g}','cramers_v':'{:.3f}','min_expected':'{:.1f}'}),use_container_width=True)
    diff=results['visitor_difference']
    st.metric(tr('Écart nouveaux moins récurrents','New minus returning conversion gap'),f"{diff['difference']*100:.2f} {tr('points','pp')}")
    st.caption(f"{tr('IC Newcombe 95 %, non ajusté','95% Newcombe CI, unadjusted')}: {diff['ci_low']*100:.2f} – {diff['ci_high']*100:.2f} {tr('points','pp')}")
    st.write(tr('Modèle à l’entrée de session : jeu de test réservé, seuil fixé à 0,5.','Session-entry model: held-out test set, fixed threshold 0.5.'))
    model=results['model']
    a,b,c=st.columns(3)
    a.metric('Average precision',f"{model['average_precision']:.3f}")
    b.metric('ROC-AUC',f"{model['roc_auc']:.3f}")
    c.metric('Brier',f"{model['brier']:.3f}")
    st.caption(tr('AP de référence constante','Constant baseline AP')+f": {model['baseline_average_precision']:.3f} · "+tr('IC bootstrap AP à 95 %','95% bootstrap AP CI')+f": {model['ap_bootstrap_ci95'][0]:.3f} – {model['ap_bootstrap_ci95'][1]:.3f}")
    detected=model['confusion_matrix'][1][1]
    total=sum(model['confusion_matrix'][1])
    positives=sum(row[1] for row in model['confusion_matrix'])
    st.warning(tr(f'Au seuil 0,5 : {detected} achats détectés sur {total}. Rappel : {model["recall"]:.2%}. Précision : {model["precision"]:.1%}, sur seulement {positives} prédictions positives.',f'At threshold 0.5: {detected} of {total} purchases detected. Recall: {model["recall"]:.2%}. Precision: {model["precision"]:.1%}, based on only {positives} positive predictions.'))
    st.caption(tr('OR exploratoires du GLM réduit sur entraînement : références récurrent, mai et semaine. Les IC ne démontrent aucun effet causal.','Exploratory reduced GLM odds ratios on training data: returning, May and weekday references. CIs do not establish causal effects.'))
    with st.expander(tr('Coefficients et détails du modèle','Coefficients and model details')):
        st.dataframe(pd.read_csv(ROOT/'reports/glm_odds_ratios.csv'),use_container_width=True)
        st.write(tr('Variables à l’entrée uniquement. Une catégorie de navigateur inconnue au test est encodée comme référence.','Entry features only. One unseen browser category in the test set is encoded as the reference.'))
with tabs[3]:
    if english:
        st.markdown('**Decision aid:** randomize a product comparison tool; primary metric: purchase conversion.\n\n**Returning visitors:** test a resume-browsing module without assuming loyalty.\n\n**Busy periods:** test clearer delivery information, blocked by period.\n\nAssign by visitor, keep assignment stable, monitor latency, refunds and complaints. Pre-register sample size and horizon; no peeking. No lift has been measured.')
    else:
        st.markdown('**Aide au choix :** randomiser un comparateur produit ; KPI principal : conversion.\n\n**Visiteurs récurrents :** tester une reprise de navigation sans supposer la fidélité.\n\n**Périodes actives :** tester une information de livraison plus claire, avec blocage par période.\n\nRandomiser par visiteur, stabiliser l’affectation, surveiller latence, remboursements et plaintes. Préenregistrer taille et durée ; pas d’arrêt opportuniste. Aucun gain mesuré.')
st.caption('Sakar & Kastro (2018) · UCI · DOI 10.24432/C5F88Q · CC BY 4.0. Revenue = purchase indicator, not sales amount.')
