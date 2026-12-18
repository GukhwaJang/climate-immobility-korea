Dynamics of (im)mobility under five climate risks: Evidence from a nationwide scenario survey in South Korea
Survey instruments, codebook and analysis code

==========================================================================
FILES
==========================================================================

Questionnaire_KOR.docx   Survey questionnaire as administered (Korean)
Questionnaire_ENG.docx   English translation of the questionnaire
Codebook.xlsx            Definition, source item and coding of every variable
                         in the analytical dataset
prepare_data.py          Python code that builds Analysis_data.xlsx from
                         Raw_data_coded.xlsx (exclusion, recoding, types)
analysis.py              Python code for all analyses reported in the article
README.txt               This file

The survey data are not included in this repository. The protocol approved by
the Institutional Review Board of Seoul National University (IRB No.
2608/003-016) limits access to the individual-level data to
the principal investigator and the reporting of results to aggregate
statistics. De-identified data are available from the corresponding author on
reasonable request, subject to approval by the Institutional Review Board
of Seoul National University.


==========================================================================
1. SURVEY
==========================================================================

The survey was approved by the Institutional Review Board of Seoul National
University (IRB No. 2608/003-016) and was conducted after this approval, in
August 2026. It was administered online through the panel of a professional
survey company to Korean adults aged 19-79. Respondents read the information
sheet and gave informed consent online before starting the survey (item SQ5).
A total of 1,000 complete responses were obtained.

The survey was conducted in Korean. Questionnaire_KOR.docx is the instrument
as administered, including the information sheet, the consent form and the
programming instructions; Questionnaire_ENG.docx is an English translation.
The name and contact details of the principal investigator are replaced
with "○○○" in both files.

The survey asked about the perceived effects of seven climate hazards. For
six of them (all except air quality), respondents were shown three scenarios
(current, moderate and severe) and rated their migration aspiration, actual
possibility of migration and necessity of migration under each, chose where
they would move, and gave their reasons for not leaving. The survey also
asked about climate change interest, direct damage experience, housing,
income and assets, household composition, residential history and
employment.


==========================================================================
2. ANALYTICAL DATASET
==========================================================================

Sample
Of the 1,000 respondents, 126 were excluded because their responses were
internally inconsistent, leaving 874 respondents for analysis. A respondent
was excluded if any of the following applied under any of the five hazards
analysed:
  (a) the most important reason for not leaving was "able to adapt, the risk
      is not large", but necessity of migration under the severe scenario was
      5 (76 respondents);
  (b) migration aspiration under the current scenario was two or more points
      higher than under the severe scenario (27 respondents);
  (c) the respondent answered "cannot afford to move at all regardless of
      cost" to the adaptation-cost threshold item (Q29), but rated the actual
      possibility of migration under the severe scenario as 5 (27 respondents).
Four respondents met more than one criterion.

Hazards and items used
The study analyses five of the seven hazards: heatwave and tropical nights,
urban flooding and heavy rainfall, wildfire, storm surge and coastal
flooding, and long-term sea-level rise. Earthquake and air quality were not
analysed. From the full questionnaire, only the following items were
extracted:
  - migration aspiration under the severe scenario (Q11, Q14, Q17, Q23, Q26)
  - the most important reason for not leaving (Q13-1, Q16-1, Q19-1, Q25-1,
    Q28-1), where "I plan to leave" identifies movers
  - direct damage experience (Q5, Q6, Q7, Q9); no item was asked for
    sea-level rise, so storm surge and coastal flooding experience (Q9) is
    used for that hazard; code 6 "not applicable (inland residence)" of Q9
    is recoded to 1 "almost none";
    see the robustness check in analysis.py, which
    excludes these observations
  - climate change interest (Q1), adaptation-cost threshold (Q29)
  - sex and age (SQ1, SQ2), education (DQ1), household size and composition
    (DQ3, DQ3-1), residential history (DQ4), housing tenure (DQ5), income
    (DQ9), net assets (DQ10), housing cost and debt burden (DQ11), economic
    activity (DQ13) and job retention after moving (DQ16)

The analytical dataset (Analysis_data.xlsx, not included) contains three
sheets:
  - "respondent": one row per respondent (874 rows), with the explanatory
    variables, and for each hazard the migration aspiration, reason for not
    leaving, damage experience and (im)mobility response type, plus the
    cross-hazard pattern (always mover, conditional stayer, always stayer)
  - "person_hazard": one row per respondent and hazard (4,370 rows), used for
    the hazard-level analyses
  - "codebook": provided here as Codebook.xlsx
prepare_data.py builds this dataset from the raw survey responses (not
included).


==========================================================================
3. ANALYSIS
==========================================================================

All analyses were performed in Python (packages: pandas, numpy, scipy,
statsmodels, openpyxl, matplotlib). analysis.py reads Analysis_data.xlsx (not included
in this repository) from the same folder and reproduces Tables 2-5,
Supplementary Table S1 and Fig. 2; results are printed to the console and
the figure is saved as Fig2.png.

  - Descriptive statistics of the analytical sample (Table 2)
  - Distribution of the six (im)mobility response types by hazard and of the
    three cross-hazard patterns (Supplementary Table S1, Fig. 2)
  - Comparison of the three cross-hazard patterns: Kruskal-Wallis tests for
    continuous and ordinal variables and chi-square tests for categorical
    variables, with pairwise Dunn tests and Fisher's exact tests with Holm
    correction (Table 3)
  - Multinomial logistic regression of the form of immobility among stayers
    (3,717 person-hazard observations), with respondent-clustered standard
    errors and voluntary/acquiescent immobility as the reference (Table 4);
    checks of multicollinearity (VIF), observations per parameter, linearity
    of ordinal variables (squared terms, cluster-robust Wald tests with Holm
    correction) and IIA (Hausman-McFadden tests)
  - Average predicted shares of the four forms of immobility by condition
    (Table 5)
  - Robustness check: the Table 4 model re-estimated without the long-term
    sea-level rise observations, for which damage experience is proxied by
    storm surge and coastal flooding experience


==========================================================================
CONTACT
==========================================================================

Gukhwa Jang, Seoul National University (rnrghk6811@snu.ac.kr)
