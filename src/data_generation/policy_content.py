"""Synthetic insurance policy wordings used to feed the RAG demo.

Every policy is fictitious (Contoso / Fabrikam are fictional companies). Each
document deliberately contains specific, non-guessable facts (limits, waiting
periods, codes, phone numbers) so that retrieval quality can be measured with
the questions in ``eval_questions.py``.

Content model
-------------
A policy is a dict with metadata + a list of sections. A section is
``S(title, *blocks)`` and a block is one of ``P`` (paragraph), ``UL`` (bullets),
``OL`` (numbered list), ``T`` (table) or a nested ``S`` (sub-section).
"""


def P(text):
    return ("p", text)


def UL(*items):
    return ("ul", list(items))


def OL(*items):
    return ("ol", list(items))


def T(headers, rows, caption=None):
    return ("table", headers, rows, caption)


def S(title, *blocks):
    return ("section", title, list(blocks))


# ---------------------------------------------------------------------------
# Shared building blocks (parameterised by each policy)
# ---------------------------------------------------------------------------

def preamble(p):
    return S(
        "Preamble",
        P(f"This is a contract of insurance between You and Us which is subject to the payment of the full premium in "
          f"advance and the terms, conditions and exclusions of this Policy. This Policy has been issued on the basis of "
          f"the Disclosure to Information Norm, including the information provided by You in the Proposal Form."),
        P(f"Product name: <b>{p['product']}</b>. Product code (UIN): <b>{p['uin']}</b>. Issued by {p['insurer']}."),
        P("<i>Please inform Us immediately of any change in the address or any other changes affecting You or any "
          "Insured Person. The terms defined in Section 2 (Definitions) and used elsewhere in the Policy in Initial "
          "Capitals shall have the meaning set out against them in Section 2.</i>"),
    )


def schedule(p):
    rows = [[k, v] for k, v in p["schedule"]]
    return S("Policy Schedule (Summary)", T(["Item", "Details"], rows))


def general_conditions(p):
    c = p["conditions"]
    return S(
        "General Terms and Clauses",
        S("Free Look Period",
          P(f"You shall be allowed a free look period of <b>{c['free_look']} days</b> from the date of receipt of the "
            f"Policy document to review the terms and conditions and to return it if not acceptable. If no claim has "
            f"been made, You are entitled to a refund of the premium paid less stamp duty and any medical examination "
            f"expenses. The Free Look Period does not apply to renewals.") if c["free_look"] else
          P("No Free Look Period applies to this Policy. Refer to the Cancellation clause below.")),
        S("Cancellation",
          P(f"You may cancel this Policy by giving <b>{c['cancel_notice']} days'</b> written notice. Premium for the "
            f"unexpired period will be refunded as per the table below, provided no claim has been lodged or admitted."),
          T(["Policy in-force up to", "Refund of premium (%)"], c["refund_table"]),
          P("We may cancel the Policy at any time on grounds of misrepresentation, non-disclosure of material facts "
            "or fraud by giving 15 days' written notice, without any refund of premium.")),
        S("Renewal and Grace Period",
          P((f"The Policy is ordinarily renewable except on grounds of fraud or misrepresentation. A Grace Period of "
             f"<b>{c['grace']} days</b> is allowed after the due date to pay the renewal premium without losing "
             f"continuity benefits. Coverage is not available during the Grace Period. "
             if c["grace"] else "The renewal premium must be paid on or before the expiry date of the Policy. ")
            + c.get("renewal_extra", ""))),
        S("Claim Settlement",
          P(f"We shall settle or reject a claim within <b>{c['settlement_days']} days</b> from the date of receipt of "
            f"the last necessary document. Where an investigation is warranted it shall be completed within "
            f"{c['investigation_days']} days, and the claim settled within {c['investigation_days'] + 15} days. In case "
            f"of delay We shall pay interest at <b>{c['penal_interest']}</b> above the bank rate.")),
        S("Fraud",
          P("If any claim is in any respect fraudulent, or if any false statement or declaration is made or used in "
            "support thereof, all benefits under this Policy and the premium paid shall be forfeited. Amounts already "
            "paid against fraudulent claims shall be repaid jointly and severally by all recipients.")),
        S("Redressal of Grievance",
          P(f"In case of any grievance You may contact Us through: Website {p['website']}; Toll free "
            f"<b>{p['helpline']}</b>; E-mail {p['email']}. Courier: Customer Services Department, {p['insurer']}, "
            f"{p['address']}."),
          P(f"If You are not satisfied with the response within {c['grievance_days']} days, You may escalate to the "
            f"Grievance Redressal Officer at {p['gro_email']} and thereafter approach the Insurance Ombudsman."),
          ),
        S("Territorial Jurisdiction and Disputes",
          P(f"{c['territory']} Any dispute concerning the interpretation of this Policy shall be governed by the laws "
            f"of {c['law']}.")),
    )


# ---------------------------------------------------------------------------
# Policy 1 - Essential Health
# ---------------------------------------------------------------------------

POLICY1 = dict(
    file="policy1",
    title=("Essential", "Health Insurance Policy"),
    color="#c0504d",
    product="Contoso Essential Health Plan",
    uin="CHIHLIP26011V012526",
    insurer="Contoso Health Insurance Company Limited",
    address="D-5, 2nd Floor, Logix Infotech Park, Sector 59, Noida, Uttar Pradesh, 201301",
    website="www.contoso.com",
    helpline="1860-500-1111",
    email="essential.care@contoso.com",
    gro_email="GRO.essential@contoso.com",
    schedule=[
        ("Plan", "Essential (Individual / Family Floater)"),
        ("Base Sum Insured options", "INR 2 lacs, 3 lacs, 5 lacs, 7.5 lacs, 10 lacs"),
        ("Policy term", "1 year"),
        ("Entry age", "18 to 55 years (adults); 91 days to 25 years (dependent children)"),
        ("Room Rent limit", "1% of Base Sum Insured per day (single private room for SI of 7.5 lacs and above)"),
        ("ICU limit", "2% of Base Sum Insured per day"),
        ("Co-payment", "10% on every claim if Insured Person's age at entry is 56 years or above"),
        ("Cumulative bonus", "10% of Base SI per claim-free year, maximum 50%"),
    ],
    sections=[
        S("Definitions",
          P("For the purposes of this Policy the following words shall have the meanings given below."),
          OL(
              "<b>Accident</b> means a sudden, unforeseen and involuntary event caused by external, visible and violent means.",
              "<b>Cashless Facility</b> means a facility extended by the insurer where payments of the costs of treatment are directly made to the Network Provider to the extent pre-authorization is approved.",
              "<b>Co-payment</b> means a cost-sharing requirement under which the Insured Person bears a specified percentage of the admissible claim amount. A Co-payment does not reduce the Sum Insured.",
              "<b>Day Care Treatment</b> means medical treatment or surgical procedure undertaken under general or local anaesthesia in a Hospital or Day Care Centre in less than 24 hours because of technological advancement.",
              "<b>Grace Period</b> means the specified period of time immediately following the premium due date during which payment can be made to renew the Policy without loss of continuity benefits.",
              "<b>Hospital</b> means any institution with at least 10 inpatient beds in towns with population below 10,00,000 and 15 inpatient beds elsewhere, qualified nursing staff round the clock, a fully equipped operation theatre and daily patient records.",
              "<b>Hospitalization</b> means admission in a Hospital for a minimum period of 24 consecutive Inpatient Care hours, except for Day Care Treatments.",
              "<b>Pre-existing Disease</b> means any condition, ailment, injury or disease diagnosed by a physician or for which medical advice or treatment was received within 48 months prior to the effective date of the first Policy.",
              "<b>Cumulative Bonus</b> means an increase in the Sum Insured granted for every claim-free Policy Year.",
          )),
        S("Benefits covered under the Policy",
          S("Inpatient Care",
            P("We will indemnify the Medical Expenses incurred on the Insured Person's Hospitalization during the Policy Period, provided the Hospitalization is Medically Necessary. Covered expenses include Room Rent, nursing, Medical Practitioners' fees, investigations, medicines, operation theatre charges and the cost of implants."),
            P("If the Insured Person occupies a room category higher than eligible, all Associated Medical Expenses shall be pro-rated in the proportion of the eligible Room Rent to the Room Rent actually incurred.")),
          S("Pre-hospitalization Medical Expenses",
            P("We will indemnify Medical Expenses incurred during the <b>30 days</b> immediately preceding admission, for the same condition, on a Reimbursement basis only.")),
          S("Post-hospitalization Medical Expenses",
            P("We will indemnify Medical Expenses incurred during the <b>60 days</b> immediately following discharge, for the same condition, on a Reimbursement basis only.")),
          S("Day Care Treatment",
            P("All Day Care Treatments listed in Annexure A (171 procedures) are covered up to the Sum Insured. OPD treatment is not covered under this benefit.")),
          S("Emergency Ambulance",
            P("Road ambulance expenses are covered up to <b>INR 2,000 per Hospitalization</b>, for one transfer per Hospitalization, provided a claim under Inpatient Care is admissible.")),
          S("AYUSH Treatment",
            P("Inpatient treatment under Ayurveda, Yoga, Unani, Siddha and Homeopathy in a government recognised AYUSH Hospital is covered up to <b>25% of the Base Sum Insured</b>.")),
          S("Cumulative Bonus",
            P("For every claim-free Policy Year, the Sum Insured will be increased by <b>10% of the Base Sum Insured</b>, subject to a maximum of <b>50%</b>. In case of a claim, the Cumulative Bonus will be reduced by 10% in the following year, but the Base Sum Insured will never be reduced.")),
          S("Annual Preventive Health Check-up",
            P("Every adult Insured Person can avail one preventive health check-up per Policy Year at Our empanelled centres from the second Policy Year onwards, up to <b>INR 1,500 per adult</b>.")),
          ),
        S("Sub-limits on specific treatments",
          T(["Treatment", "Limit per Policy Year"], [
              ["Cataract surgery", "INR 25,000 per eye"],
              ["Total knee replacement", "INR 1,00,000 per knee"],
              ["Hernia / Hydrocele", "INR 40,000"],
              ["Hysterectomy", "INR 50,000"],
              ["Robotic surgery", "INR 75,000"],
              ["Mental illness inpatient treatment", "Up to Sum Insured, only in a recognised mental health establishment"],
          ])),
        S("Waiting Periods",
          UL(
              "<b>Initial waiting period (Code-Excl03):</b> 30 days from the first Policy commencement date, except Accidents.",
              "<b>Specified diseases (Code-Excl02):</b> 24 months for cataract, hernia, benign prostatic hyperplasia, joint replacement, sinusitis, piles, fistula, gall bladder stones and kidney stones.",
              "<b>Pre-existing Diseases (Code-Excl01):</b> 36 months of continuous coverage.",
              "<b>Bariatric surgery:</b> 48 months.",
          )),
        S("Exclusions",
          UL(
              "Investigation and evaluation admissions (Code-Excl04).",
              "Rest cure, rehabilitation and respite care (Code-Excl05).",
              "Cosmetic or plastic surgery unless for reconstruction following an Accident, Burn or Cancer (Code-Excl08).",
              "Hazardous or adventure sports as a professional (Code-Excl09).",
              "Treatment for alcoholism, drug or substance abuse (Code-Excl12).",
              "Maternity expenses, including caesarean section, except ectopic pregnancy (Code-Excl18).",
              "Dental treatment unless arising from an Accident and requiring Hospitalization.",
              "Any treatment taken outside India.",
          )),
        S("Claims Procedure",
          S("Cashless Facility",
            P("For planned Hospitalization, pre-authorization must be requested at least <b>48 hours</b> before admission. In an Emergency, We must be informed within <b>24 hours</b> of admission. Final authorization requests must be sent at least 3 hours before discharge.")),
          S("Reimbursement",
            P("Claim documents must be submitted within <b>15 days</b> of discharge, or within 15 days of completion of post-hospitalization treatment. Required documents: claim form, original discharge summary, final bill with break-up, pharmacy bills, investigation reports, cancelled cheque and KYC documents.")),
          ),
    ],
    conditions=dict(
        free_look=15, cancel_notice=15, grace=30, settlement_days=30, investigation_days=30,
        penal_interest="2%", grievance_days=14,
        refund_table=[["Up to 30 days", "75%"], ["31 to 90 days", "50%"], ["91 to 180 days", "25%"], ["Above 180 days", "0%"]],
        territory="All benefits are available in India only and are payable in Indian Rupees.", law="India",
    ),
)

# ---------------------------------------------------------------------------
# Policy 2 - Senior Care
# ---------------------------------------------------------------------------

POLICY2 = dict(
    file="policy2",
    title=("Senior Care", "Health Insurance Policy"),
    color="#7b4f9d",
    product="Contoso Senior Care Health Plan",
    uin="CHIHLIP26022V012627",
    insurer="Contoso Health Insurance Company Limited",
    address="D-5, 2nd Floor, Logix Infotech Park, Sector 59, Noida, Uttar Pradesh, 201301",
    website="www.contoso.com/seniorcare",
    helpline="1860-500-6060",
    email="seniorcitizensupport@contoso.com",
    gro_email="GRO.senior@contoso.com",
    schedule=[
        ("Plan", "Senior Care (Individual or 2 Adults Floater)"),
        ("Base Sum Insured options", "INR 3 lacs, 5 lacs, 10 lacs, 15 lacs"),
        ("Entry age", "60 to 80 years; lifelong renewability"),
        ("Pre-policy medical check-up", "Mandatory for entry age 71 and above, 50% of cost reimbursed if proposal accepted"),
        ("Mandatory Co-payment", "20% on all claims (30% if treated outside the opted zone)"),
        ("Room Rent", "Single private air-conditioned room"),
        ("Pre/Post hospitalization", "60 days / 90 days"),
    ],
    sections=[
        S("Definitions",
          OL(
              "<b>Senior Citizen</b> means any person who has attained 60 years of age (age last birthday) on the date of proposal.",
              "<b>Domiciliary Hospitalization</b> means medical treatment for an Illness which in the normal course would require care in a Hospital but is actually taken at home because the patient cannot be moved or no Hospital bed is available.",
              "<b>Home Care Treatment</b> means treatment availed at home on a cashless basis through Our empanelled Service Provider which would otherwise have required Hospitalization.",
              "<b>Pre-existing Disease</b> means any condition diagnosed or treated within 48 months prior to the first Policy.",
              "<b>Zone</b> means the geographical region opted for premium computation: Zone A (metro cities) or Zone B (rest of India).",
          )),
        S("Benefits",
          S("Inpatient Care", P("Medical Expenses for Hospitalization of at least 24 hours are covered up to the Sum Insured, subject to the 20% mandatory Co-payment.")),
          S("Pre and Post Hospitalization", P("Pre-hospitalization expenses for <b>60 days</b> before admission and post-hospitalization expenses for <b>90 days</b> after discharge are covered.")),
          S("Domiciliary Hospitalization", P("Covered up to <b>10% of the Sum Insured</b>, provided the treatment continues for at least <b>3 consecutive days</b>.")),
          S("Home Care Treatment", P("Covered up to <b>INR 50,000 per Policy Year</b> on cashless basis for conditions such as dialysis, chemotherapy, IV antibiotics and post-operative care.")),
          S("Emergency Ambulance", P("Covered up to <b>INR 5,000 per Hospitalization</b>, including air ambulance up to <b>INR 2,50,000</b> once per Policy Year for life-threatening emergencies.")),
          S("Annual Health Check-up", P("One health check-up per Insured Person per Policy Year covering lipid profile, HbA1c, kidney and liver function tests, ECG, chest X-ray and PSA (men) / mammography (women).")),
          S("Tele-consultation", P("Unlimited tele-consultations with General Physicians through the Contoso Care app, and <b>4 specialist tele-consultations</b> per Policy Year.")),
          S("Restoration Benefit", P("If the Sum Insured is exhausted, it will be restored once per Policy Year up to <b>100%</b> of the Base Sum Insured, for an unrelated Illness only.")),
          ),
        S("Sub-limits",
          T(["Treatment", "Limit"], [
              ["Cataract", "INR 40,000 per eye, maximum 2 surgeries per Policy Year"],
              ["Total knee or hip replacement", "INR 1,50,000 per joint"],
              ["Cardiac stent (per stent)", "As per NPPA ceiling price; procedure limit INR 2,00,000"],
              ["Pacemaker implantation", "INR 1,75,000"],
              ["Prostate surgery", "INR 75,000"],
              ["Dialysis (outpatient)", "INR 1,500 per session, maximum 104 sessions per year"],
          ])),
        S("Waiting Periods",
          UL(
              "Initial waiting period: <b>30 days</b> (not applicable to Accidents).",
              "Pre-existing Diseases (including hypertension and diabetes if declared): <b>12 months</b>.",
              "Specified diseases (cataract, joint replacement, prostate, hernia, cholecystectomy): <b>24 months</b>.",
          )),
        S("Exclusions",
          UL(
              "Treatment for Alzheimer's disease and Parkinson's disease is excluded during the first 3 Policy Years.",
              "External congenital anomalies.",
              "Hearing aids, spectacles, contact lenses, walkers and wheelchairs.",
              "Custodial care, nursing home or old-age home stay without active treatment.",
              "Experimental or unproven treatments.",
              "Any treatment outside India.",
          )),
        S("Claims Procedure",
          P("For planned Hospitalization contact Us at least <b>72 hours</b> in advance. In an Emergency notify Us within <b>48 hours</b> of admission. Reimbursement claims must be filed within <b>30 days</b> of discharge. Senior citizens have access to a dedicated claims desk and doorstep document pick-up in 120 cities."),
          ),
    ],
    conditions=dict(
        free_look=30, cancel_notice=15, grace=30, settlement_days=30, investigation_days=30,
        penal_interest="2%", grievance_days=7,
        refund_table=[["Up to 30 days", "80%"], ["31 to 90 days", "55%"], ["91 to 180 days", "30%"], ["Above 180 days", "0%"]],
        renewal_extra="Renewal is lifelong and cannot be denied on account of age or claims experience.",
        territory="Benefits are available in India only.", law="India",
    ),
)

# ---------------------------------------------------------------------------
# Policy 3 - Critical Illness
# ---------------------------------------------------------------------------

POLICY3 = dict(
    file="policy3",
    title=("Critical Illness", "Shield Policy"),
    color="#1f6f8b",
    product="Contoso Critical Illness Shield",
    uin="CHIHLIP26033V012728",
    insurer="Contoso Health Insurance Company Limited",
    address="D-5, 2nd Floor, Logix Infotech Park, Sector 59, Noida, Uttar Pradesh, 201301",
    website="www.contoso.com/cishield",
    helpline="1860-500-3232",
    email="cishield@contoso.com",
    gro_email="GRO.ci@contoso.com",
    schedule=[
        ("Type", "Fixed benefit (lump sum) critical illness insurance"),
        ("Sum Insured options", "INR 5 lacs to 50 lacs in multiples of 5 lacs"),
        ("Covered illnesses", "32 Critical Illnesses (Plan Silver: 15, Plan Gold: 32)"),
        ("Policy term", "1, 2 or 3 years"),
        ("Entry age", "18 to 65 years; renewable for life"),
        ("Waiting period", "90 days from first Policy inception"),
        ("Survival period", "15 days after the first diagnosis"),
    ],
    sections=[
        S("Definitions",
          OL(
              "<b>Critical Illness</b> means any of the illnesses, medical events or surgical procedures listed in Section 3, diagnosed during the Policy Period.",
              "<b>Survival Period</b> means the period of <b>15 days</b> following the first diagnosis of a Critical Illness for which the Insured Person must survive for the benefit to become payable.",
              "<b>Waiting Period</b> means the initial period of <b>90 days</b> from the inception of the first Policy during which no Critical Illness claim is admissible, except for Accidental events.",
              "<b>Lump Sum Benefit</b> means a fixed amount equal to 100% of the Sum Insured payable on the first diagnosis of a covered Critical Illness.",
          )),
        S("Benefits",
          S("Critical Illness Lump Sum",
            P("On the first diagnosis of a covered Critical Illness after the Waiting Period and subject to the Survival Period, We will pay <b>100% of the Sum Insured</b> as a lump sum. Once paid, the Policy terminates for that Insured Person.")),
          S("Early-stage Cancer Benefit (Plan Gold only)",
            P("On diagnosis of carcinoma in situ or early-stage prostate or thyroid cancer, We will pay <b>25% of the Sum Insured</b>, maximum INR 5,00,000. This amount is deducted from the main lump sum benefit.")),
          S("Second Opinion",
            P("One expert second medical opinion from a panel of specialists in India or abroad per Critical Illness, free of cost.")),
          S("Premium Waiver",
            P("If the Insured Person is diagnosed with an early-stage condition, premiums for the next <b>3 Policy Years</b> are waived.")),
          ),
        S("List of covered Critical Illnesses",
          T(["No.", "Critical Illness", "Plan Silver", "Plan Gold"], [
              ["1", "Cancer of specified severity", "Yes", "Yes"],
              ["2", "Myocardial infarction (first heart attack of specified severity)", "Yes", "Yes"],
              ["3", "Open chest CABG", "Yes", "Yes"],
              ["4", "Open heart replacement or repair of heart valves", "Yes", "Yes"],
              ["5", "Kidney failure requiring regular dialysis", "Yes", "Yes"],
              ["6", "Major organ / bone marrow transplant", "Yes", "Yes"],
              ["7", "Stroke resulting in permanent symptoms", "Yes", "Yes"],
              ["8", "Permanent paralysis of limbs", "Yes", "Yes"],
              ["9", "Multiple sclerosis with persisting symptoms", "Yes", "Yes"],
              ["10", "Coma of specified severity (96 hours)", "Yes", "Yes"],
              ["11", "Motor neurone disease with permanent symptoms", "Yes", "Yes"],
              ["12", "Benign brain tumour", "Yes", "Yes"],
              ["13", "End stage liver failure", "Yes", "Yes"],
              ["14", "Third degree burns (20% of body surface)", "Yes", "Yes"],
              ["15", "Blindness", "Yes", "Yes"],
              ["16 - 32", "Aplastic anaemia, deafness, loss of speech, Parkinson's disease, Alzheimer's disease, primary pulmonary hypertension, surgery of aorta, end stage lung failure, major head trauma, loss of limbs, apallic syndrome, Creutzfeldt-Jakob disease, cardiomyopathy, muscular dystrophy, poliomyelitis, systemic lupus erythematosus with renal involvement, medullary cystic disease", "No", "Yes"],
          ])),
        S("Specific Exclusions",
          UL(
              "Any Critical Illness diagnosed within the 90-day Waiting Period.",
              "Death of the Insured Person within the 15-day Survival Period.",
              "Pre-existing Diseases until <b>48 months</b> of continuous coverage.",
              "Critical Illness arising from HIV/AIDS.",
              "Self-inflicted injury, attempted suicide, war, nuclear contamination.",
              "Illness caused by smoking-related conditions if the Insured Person declared non-smoker status falsely.",
          )),
        S("Claims Procedure",
          P("A claim must be intimated within <b>30 days</b> of diagnosis by calling 1860-500-3232 or via the Contoso app. Documents: claim form, diagnosis report confirmed by a specialist, histopathology report (for cancer), discharge summary, KYC and cancelled cheque. The claim will be paid after the Survival Period has elapsed."),
          ),
    ],
    conditions=dict(
        free_look=15, cancel_notice=15, grace=30, settlement_days=21, investigation_days=30,
        penal_interest="2%", grievance_days=14,
        refund_table=[["Up to 1 month", "70%"], ["Up to 3 months", "45%"], ["Up to 6 months", "20%"], ["Above 6 months", "0%"]],
        territory="Diagnosis anywhere in the world is covered if confirmed by a Medical Practitioner in India.", law="India",
    ),
)

# ---------------------------------------------------------------------------
# Policy 4 - Travel
# ---------------------------------------------------------------------------

POLICY4 = dict(
    file="policy4",
    title=("Travel Protect", "International Policy"),
    color="#2e7d32",
    product="Fabrikam Travel Protect International",
    uin="FGITRIP26044V012829",
    insurer="Fabrikam General Insurance Company Limited",
    address="Tower B, 12th Floor, Cyber Park, DLF Phase 3, Gurugram, Haryana, 122002",
    website="www.fabrikam-insurance.com",
    helpline="1800-209-4040",
    email="travelclaims@fabrikam-insurance.com",
    gro_email="grievance@fabrikam-insurance.com",
    schedule=[
        ("Plans", "Silver (USD 50,000), Gold (USD 250,000), Platinum (USD 500,000)"),
        ("Maximum trip duration", "180 days per single trip; 45 days per trip under Annual Multi-Trip"),
        ("Entry age", "6 months to 70 years"),
        ("Geographical scope", "Worldwide including USA & Canada, or Worldwide excluding USA & Canada"),
        ("Standard deductible", "USD 100 per claim for Medical Expenses"),
        ("24x7 assistance", "+91-124-466-7700 (collect calls accepted)"),
    ],
    sections=[
        S("Definitions",
          OL(
              "<b>Trip</b> means a journey outside India starting from the time the Insured Person passes immigration at the departure airport and ending on return to India or expiry of the Policy, whichever is earlier.",
              "<b>Common Carrier</b> means any licensed airline, ship, train or bus operating on a regular published schedule.",
              "<b>Deductible</b> means the amount the Insured Person bears for each claim before benefits become payable.",
              "<b>Emergency Medical Evacuation</b> means the transfer of the Insured Person to the nearest adequate medical facility when deemed medically necessary by Our assistance provider.",
          )),
        S("Table of Benefits",
          T(["Benefit", "Silver", "Gold", "Platinum", "Deductible"], [
              ["Medical expenses including evacuation", "USD 50,000", "USD 250,000", "USD 500,000", "USD 100"],
              ["Dental pain relief", "USD 300", "USD 500", "USD 500", "USD 50"],
              ["Repatriation of mortal remains", "USD 5,000", "USD 10,000", "USD 15,000", "Nil"],
              ["Personal accident (death / PTD)", "USD 10,000", "USD 25,000", "USD 50,000", "Nil"],
              ["Trip cancellation", "Not covered", "USD 2,000", "USD 5,000", "USD 100"],
              ["Trip delay (more than 6 hours)", "USD 50 per 6 hours, max USD 300", "USD 50 per 6 hours, max USD 400", "USD 50 per 6 hours, max USD 500", "6 hours"],
              ["Delay of checked-in baggage (more than 12 hours)", "USD 100", "USD 200", "USD 300", "12 hours"],
              ["Total loss of checked-in baggage", "USD 500", "USD 1,000", "USD 1,500", "Nil"],
              ["Loss of passport", "USD 150", "USD 250", "USD 300", "USD 25"],
              ["Personal liability", "USD 50,000", "USD 100,000", "USD 200,000", "USD 200"],
              ["Hijack distress allowance", "USD 50 per day, max USD 500", "USD 75 per day, max USD 750", "USD 100 per day, max USD 1,000", "12 hours"],
          ])),
        S("Benefit Conditions",
          S("Medical Expenses", P("Covers Hospitalization, outpatient treatment, prescribed medicines and Emergency Medical Evacuation for sudden Illness or Injury during the Trip. Pre-existing Diseases are covered only in life-threatening situations up to <b>USD 1,500</b>.")),
          S("Trip Cancellation", P("Covers non-refundable prepaid travel and accommodation costs if the Trip is cancelled due to death or Hospitalization of the Insured Person or an immediate family member, natural disaster at the destination, or a court summons. The cancellation must occur at least 24 hours before departure.")),
          S("Baggage Delay", P("If checked-in baggage is delayed by more than <b>12 hours</b>, We will reimburse emergency purchases of toiletries and clothing up to the plan limit on submission of the Property Irregularity Report (PIR) issued by the airline.")),
          S("Loss of Passport", P("Covers the cost of obtaining a duplicate or emergency travel document. The loss must be reported to the local police within <b>24 hours</b> and a police report obtained.")),
          ),
        S("Exclusions",
          UL(
              "Travel undertaken against the advice of a Medical Practitioner or for the purpose of obtaining medical treatment.",
              "Pregnancy and childbirth, except complications before the 24th week.",
              "Participation in winter sports, mountaineering above 4,000 metres, scuba diving below 30 metres or motor racing.",
              "Travel to Afghanistan, North Korea, Syria, Iran, Cuba or any country under a government travel ban.",
              "Losses due to war, terrorism (except medical expenses), nuclear perils or pandemics declared before departure.",
              "Unattended baggage, cash, jewellery and electronic devices in checked-in baggage.",
          )),
        S("Claims Procedure",
          P("For Hospitalization abroad, call the 24x7 assistance centre at <b>+91-124-466-7700</b> before admission to arrange cashless treatment. All other claims must be intimated within <b>30 days</b> of return to India, and documents submitted within <b>60 days</b>. Required documents: claim form, passport copy with entry/exit stamps, boarding passes, original bills, PIR (baggage), police report (theft/passport)."),
          P("Claims are paid in Indian Rupees at the RBI reference exchange rate on the date of payment."),
          ),
    ],
    conditions=dict(
        free_look=0, cancel_notice=7, grace=0, settlement_days=30, investigation_days=30,
        penal_interest="2%", grievance_days=14,
        refund_table=[["Before the Trip start date", "100% less INR 250 cancellation fee"], ["After the Trip start date", "No refund"]],
        renewal_extra="Single-trip policies cannot be renewed; they may be extended online once by up to 60 days before expiry.",
        territory="Benefits apply only during the Trip outside India.", law="India",
    ),
)

# ---------------------------------------------------------------------------
# Policy 5 - Motor
# ---------------------------------------------------------------------------

POLICY5 = dict(
    file="policy5",
    title=("Motor Secure", "Private Car Package Policy"),
    color="#d35400",
    product="Fabrikam Motor Secure - Private Car Package",
    uin="FGIMOTP26055V012930",
    insurer="Fabrikam General Insurance Company Limited",
    address="Tower B, 12th Floor, Cyber Park, DLF Phase 3, Gurugram, Haryana, 122002",
    website="www.fabrikam-insurance.com/motor",
    helpline="1800-209-5050",
    email="motorclaims@fabrikam-insurance.com",
    gro_email="grievance@fabrikam-insurance.com",
    schedule=[
        ("Cover", "Package: Own Damage (Section I) + Liability to Third Parties (Section II) + PA Owner-Driver (Section III)"),
        ("Insured Declared Value (IDV)", "Manufacturer's listed selling price adjusted by the depreciation table in Section 4"),
        ("Compulsory deductible", "INR 1,000 (up to 1500 cc); INR 2,000 (above 1500 cc)"),
        ("PA cover for owner-driver", "INR 15,00,000"),
        ("Roadside assistance", "24x7 on 1800-209-5050, up to 4 towing events per year within 50 km"),
    ],
    sections=[
        S("Definitions",
          OL(
              "<b>Insured Declared Value (IDV)</b> means the value of the vehicle fixed at the commencement of each Policy period, which is the maximum amount payable in case of total loss or theft.",
              "<b>Constructive Total Loss (CTL)</b> means a loss where the aggregate cost of retrieval and repair exceeds <b>75% of the IDV</b>.",
              "<b>No Claim Bonus (NCB)</b> means a discount on the Own Damage premium for claim-free years.",
              "<b>Authorised Garage</b> means a garage in Our network where cashless repairs are available (over 4,800 garages across India).",
          )),
        S("Section I - Own Damage",
          P("We will indemnify You against loss or damage to the vehicle by fire, explosion, self-ignition, lightning, burglary, theft, riot, strike, terrorism, earthquake, flood, cyclone, landslide, and accidental external means, and while in transit by road, rail, inland waterway, lift or air."),
          ),
        S("Depreciation applicable to parts",
          T(["Part", "Rate of depreciation"], [
              ["Rubber, nylon, plastic parts, tyres, tubes, batteries and air bags", "50%"],
              ["Fibre glass components", "30%"],
              ["All parts made of glass", "Nil"],
          ]),
          T(["Age of vehicle", "Depreciation on metal parts / IDV"], [
              ["Not exceeding 6 months", "5%"],
              ["6 months to 1 year", "15%"],
              ["1 year to 2 years", "20%"],
              ["2 years to 3 years", "30%"],
              ["3 years to 4 years", "40%"],
              ["4 years to 5 years", "50%"],
          ])),
        S("No Claim Bonus",
          T(["Claim-free period", "NCB on Own Damage premium"], [
              ["1 year", "20%"], ["2 consecutive years", "25%"], ["3 consecutive years", "35%"],
              ["4 consecutive years", "45%"], ["5 consecutive years", "50%"],
          ]),
          P("NCB is lost if a claim is made, and is forfeited if the Policy is not renewed within <b>90 days</b> of expiry. NCB is attached to the owner, not the vehicle, and can be transferred to a new vehicle of the same class."),
          ),
        S("Section II - Liability to Third Parties",
          P("Unlimited liability for death or bodily injury of third parties, and liability for third-party property damage up to <b>INR 7,50,000</b>, as per the Motor Vehicles Act, 1988."),
          ),
        S("Optional Add-on Covers",
          T(["Add-on", "Description"], [
              ["Zero Depreciation (Bumper-to-Bumper)", "No depreciation deducted on parts; maximum 2 claims per year; available for cars up to 5 years old"],
              ["Engine Protect", "Covers engine damage due to water ingression or oil leakage; deductible INR 5,000"],
              ["Return to Invoice", "Pays the gap between IDV and invoice price on total loss or theft; cars up to 3 years old"],
              ["Key Replacement", "Up to INR 25,000 per year"],
              ["NCB Protector", "Retains NCB for 1 claim per year"],
              ["Consumables Cover", "Covers nuts, bolts, engine oil, coolant and AC gas"],
          ])),
        S("Exclusions",
          UL(
              "Normal wear and tear, mechanical or electrical breakdown.",
              "Damage while the vehicle is driven by a person without a valid driving licence.",
              "Damage while driving under the influence of alcohol or drugs.",
              "Use of the vehicle for hire or reward, racing or speed testing.",
              "Consequential loss and depreciation (unless add-on purchased).",
              "Damage to tyres unless the vehicle is damaged at the same time (tyre liability limited to 50% of replacement cost).",
          )),
        S("Claims Procedure",
          UL(
              "Intimate accident claims within <b>48 hours</b> on 1800-209-5050 or the Fabrikam app; do not move the vehicle before survey unless required for safety.",
              "In case of theft, lodge an FIR with the police within <b>24 hours</b> and inform Us immediately. The theft claim is settled after the police issue a non-traceable report, typically within 90 days.",
              "Survey: Our surveyor will inspect the vehicle within 24 hours for claims up to INR 50,000 (self-video survey allowed) and within 48 hours otherwise.",
              "Documents: claim form, RC copy, driving licence, FIR (theft / third-party injury), repair estimate, original invoices and payment receipts.",
          )),
    ],
    conditions=dict(
        free_look=0, cancel_notice=7, grace=0, settlement_days=30, investigation_days=30,
        penal_interest="2%", grievance_days=15,
        refund_table=[["Up to 1 month", "80%"], ["Up to 3 months", "60%"], ["Up to 6 months", "40%"], ["Up to 9 months", "20%"], ["Above 9 months", "0%"]],
        renewal_extra="No grace period applies to motor policies: a vehicle without valid insurance cannot be used on a public road.",
        territory="Cover applies in India, and in Nepal, Bhutan, Bangladesh, Sri Lanka and Maldives on payment of extra premium.", law="India",
    ),
)

# ---------------------------------------------------------------------------
# Policy 6 - Home
# ---------------------------------------------------------------------------

POLICY6 = dict(
    file="policy6",
    title=("Home Shield", "Comprehensive Policy"),
    color="#5d6d7e",
    product="Fabrikam Home Shield Comprehensive",
    uin="FGIHOMP26066V013031",
    insurer="Fabrikam General Insurance Company Limited",
    address="Tower B, 12th Floor, Cyber Park, DLF Phase 3, Gurugram, Haryana, 122002",
    website="www.fabrikam-insurance.com/home",
    helpline="1800-209-6060",
    email="homeclaims@fabrikam-insurance.com",
    gro_email="grievance@fabrikam-insurance.com",
    schedule=[
        ("Structure Sum Insured", "Reconstruction cost: built-up area x INR 2,400 per sq. ft. (minimum INR 10 lacs)"),
        ("Contents Sum Insured", "Up to 30% of the Structure Sum Insured without itemised list"),
        ("Policy term", "1 to 10 years (long-term discount up to 30%)"),
        ("Standard excess", "INR 10,000 per claim for earthquake and flood; INR 5,000 for other perils"),
        ("Valuables limit", "Jewellery and curios up to 20% of Contents Sum Insured, maximum INR 5,00,000"),
    ],
    sections=[
        S("Definitions",
          OL(
              "<b>Structure</b> means the building including permanent fixtures, compound wall, garage, water tanks and solar panels.",
              "<b>Contents</b> means household goods, furniture, electronic equipment and personal effects belonging to You or Your family members living with You.",
              "<b>Reinstatement Value</b> means the cost of rebuilding or replacing property with new property of the same kind, without deduction for depreciation.",
              "<b>Unoccupancy</b> means the Home remaining unoccupied for more than <b>30 consecutive days</b>.",
          )),
        S("Insured Perils",
          OL(
              "Fire, lightning, explosion and implosion.",
              "Storm, cyclone, typhoon, tempest, hurricane, tornado, flood and inundation.",
              "Earthquake, volcanic eruption, landslide and rockslide.",
              "Bursting or overflowing of water tanks and pipes.",
              "Impact damage by any rail or road vehicle or animal.",
              "Riot, strike, malicious damage and terrorism.",
              "Burglary and housebreaking (Contents only).",
              "Accidental damage to electronic equipment (if opted).",
          )),
        S("Additional Benefits",
          T(["Benefit", "Limit"], [
              ["Alternative accommodation / loss of rent", "Up to 12 months, maximum 5% of Structure Sum Insured"],
              ["Debris removal", "Up to 2% of the claim amount"],
              ["Architects' and surveyors' fees", "Up to 5% of the claim amount"],
              ["Escalation of Structure Sum Insured", "Automatic 10% increase per year"],
              ["Personal liability", "INR 5,00,000 per year"],
              ["Emergency purchase after burglary", "INR 25,000"],
              ["Pet care (if opted)", "Veterinary expenses up to INR 20,000 for Accidental injury of a pet dog or cat"],
          ])),
        S("Basis of Settlement",
          P("Claims for the Structure are settled on <b>Reinstatement Value</b> basis. Contents up to 5 years old are settled on Reinstatement Value; older contents are settled on market value after depreciation of <b>10% per year</b>, maximum 70%."),
          P("If the Sum Insured is less than 85% of the value at risk, the claim will be reduced proportionately (under-insurance / average clause)."),
          ),
        S("Exclusions",
          UL(
              "Loss or damage if the Home is unoccupied for more than <b>30 days</b> unless You inform Us in writing.",
              "Gradual deterioration, wear and tear, rust, damp, mould, termites and vermin.",
              "Theft without forcible and violent entry, or theft by a family member or domestic help (unless convicted).",
              "Cash, bullion, securities, manuscripts and documents.",
              "Loss due to war, nuclear perils or confiscation by authorities.",
              "Property under construction or in a building not of pucca construction.",
          )),
        S("Claims Procedure",
          UL(
              "Intimate the loss within <b>7 days</b> on 1800-209-6060 or homeclaims@fabrikam-insurance.com; in case of burglary or riot, lodge an FIR within 24 hours.",
              "Take reasonable steps to minimise further loss and preserve damaged items for survey.",
              "Submit the claim form and supporting documents within <b>30 days</b>: FIR, fire brigade report (fire claims), photographs, purchase invoices, repair estimates.",
              "Claims up to INR 1,00,000 are settled on a fast-track basis within 7 days of the survey report.",
          )),
    ],
    conditions=dict(
        free_look=15, cancel_notice=15, grace=15, settlement_days=30, investigation_days=30,
        penal_interest="2%", grievance_days=15,
        refund_table=[["Up to 3 months", "75%"], ["Up to 6 months", "50%"], ["Up to 9 months", "25%"], ["Above 9 months", "0%"]],
        territory="Cover applies only to the address of the insured Home stated in the Policy Schedule.", law="India",
    ),
)

POLICIES = [POLICY1, POLICY2, POLICY3, POLICY4, POLICY5, POLICY6]
