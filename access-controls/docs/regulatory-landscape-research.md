# Fine-Grained Access Control: Regulatory Landscape Research (v0.3)

Research input for the access-controls best-practice guide (RBAC and ABAC in Unity Catalog)

Matthew Giglia | Field Engineering
Version 0.3 · Researched December 18, 2026 · Exported December 30, 2026 · Status: research draft (not legal advice)

- v0.2: added the Texas offshore-access deep dive (SB 1188, Texas Genomic Act, state contracts), plus Canada/Québec, Japan, South Korea, Singapore, South Africa and Qatar.
- v0.3: complete second pass on Texas, other states and US federal law, with exact citations, interpretation notes, a US "where can data live / who can access from where" comparison, and a list of renumbered statutes to cite correctly.

> Statuses and dates reflect public sources as of the research date. Recheck them before relying on this document. Whether a configuration satisfies a law is decided by each organization's Legal, Enterprise Architecture and Cloud Engineering teams.

## Executive summary

There is no federal US privacy or AI law that overrides state rules, and the EU's simplification package has not changed GDPR yet. **Obligations are therefore getting more fragmented, not less.** Almost every regime below says the same thing in technical terms:

- need-to-know, least-privilege access
- documented classification of sensitive data
- periodic access review
- residency or transfer controls
- provable deletion

Unity Catalog covers each of these with grants, ABAC, workspace binding, Geo enforcement, purge and audit logs. **Turning them on doesn't make an organization compliant.** Enterprise Architecture, Cloud Engineering and Legal are ultimately responsible for making sure the right policies are in place, follow best practices, and are kept up to date.

The two findings that matter most for the guide:

1. **Texas SB 1188** (in effect for EHR storage from January 1, 2026) requires electronic health records for Texas patients to be **physically maintained in the US or a US territory**. Access must be limited to people who need it for treatment, payment or operations. It is one of the few US state laws that mandates where data is stored.
2. **Identity metadata residency.** Databricks stores identities and their attributes **in the US and in each region where the customer has a workspace**. Identity attributes (department, country and so on) now drive ABAC decisions, so EMEA customers should assess this in their GDPR transfer analysis. Customers who need tighter control can use separate Databricks accounts.

## 1. Shared responsibility model

| Party | Owns |
|---|---|
| Databricks | Provides the controls: Unity Catalog grants, ABAC policies, workspace binding, Geo enforcement for Designated Services, compliance security profile, audit system tables, Data Classification |
| Enterprise Architecture | Tag scheme, policy design, data-domain and catalog layout, which scope each control is applied at |
| Cloud Engineering | Identity-provider sync, cloud region choice, cross-Geo settings, compliance security profile, network and egress, compute standards (DBR 16.4+ / serverless), BAAs with the cloud provider |
| Legal / Privacy | How each law is interpreted, whether controls are sufficient, transfer mechanisms (SCCs, DPF, BCRs), DPIAs and data protection assessments, consent design |
| Data stewards | Applying governed tags. Tagging is a security boundary, so who can tag must be restricted and every change audited |

Every regional section ends with a callout: **"Customer obligation: not satisfied by configuration alone."**

## 2. Cross-cloud parity

| Capability | AWS | Azure | GCP |
|---|---|---|---|
| ABAC row filter / column mask / GRANT policies | GA | GA | GA |
| Metastore-level, DENY, identity and context attributes | Beta | Beta | Beta |
| Identity attribute source | Automatic identity management or account SCIM 2.1 (Okta supported) | Entra ID via automatic identity management, or SCIM through the account team | Automatic identity management (recommended) or account SCIM 2.1 |
| Identity attribute limits | Users only, one value per attribute, case-sensitive, nine fixed attributes | same | same; refreshed at sign-in or by a background sync within 5 days |
| Compliance security profile + HIPAA | Yes | Yes | Yes; also requires a separate Google Cloud BAA |
| Cross-Geo default | On by default outside US/EU when no compliance security profile is set | same | same |

## 3. Regulatory register

Status values: **In force**, **Phasing in**, **Pending** (proposed or not yet effective), **Watch** (political or legal uncertainty).

### 3a. EMEA

| Regime | Status | Key dates | Access-control relevance | Primary UC controls |
|---|---|---|---|---|
| GDPR | In force; Digital Omnibus amendments pending | Council position Oct 21, 2026; Parliament has not adopted its position yet | Purpose limitation, data minimization, erasure, transfers | ABAC masks and filters, workspace binding, Geo enforcement, REORG PURGE + VACUUM |
| EU–US Data Privacy Framework | In force; **Watch** | General Court upheld it Sep 3, 2025; CJEU appeal C-703/25 P pending | Lawful transfer to US recipients | Region choice, cross-Geo off, keep SCCs as a fallback |
| EU AI Act | Phasing in | GPAI obligations from Aug 2, 2025; Art. 50 transparency from Aug 2, 2026; **Annex III high-risk delayed to Dec 2, 2027; Annex I to Aug 2, 2028** (Reg. 2026/1744) | Data governance, logging, human oversight for high-risk AI | Lineage, audit system tables, ABAC service policies, GRANT policies on model, MCP and agent services |
| EU Data Act | In force | Applies from Sep 12, 2025; product design rules Sep 12, 2026; switching and egress fees removed Jan 12, 2027 | Data access and sharing rights, switching between providers | Delta Sharing / OpenSharing (share owner must be listed in the policy's EXCEPT clause), open formats |
| DORA (FINS) | In force | Applies from Jan 17, 2025; RTS 2024/1774 | **Need-to-know / need-to-use / least privilege**, separation of duties, identity lifecycle, privileged-access logging, periodic review | Group-based grants, RBAC roles, DENY MANAGE ACCESS CONTROL, audit logs, SHOW EFFECTIVE POLICIES |
| NIS2 | In force; transposition incomplete | Due Oct 17, 2024; ES, FR, IE, NL referred to the CJEU; amendments proposed Jan 20, 2026 | Access control and asset management | Same as DORA |
| EHDS (HLS) | Phasing in | Applies Mar 26, 2027; secondary use Mar 26, 2029; genomic and other categories Mar 26, 2031 | Secure processing environments, data permits | Clean Rooms, workspace binding, ABAC |
| UK GDPR + Data (Use and Access) Act 2025 | Phasing in | Transfer changes Feb 5, 2026; commencement continues through Dec 2026 | Transfers, legitimate interests | Region and Geo controls (UK sits in the Europe Geo) |
| Switzerland nFADP | In force | Since Sep 1, 2023 | Transfers | Region and Geo controls |
| Saudi Arabia PDPL | In force | Transfer Regulation | Transfers limited to what is necessary, national-interest test | me-central2 (Dammam) on GCP; account separation |
| UAE PDPL | In force; implementing rules still missing | Executive Regulations not yet published; also check DIFC and ADGM rules | Transfers | Middle East and Africa Geo |
| Qatar PDPPL (Law No. 13 of 2016) | In force | Regulator is the National Cyber Security Agency (NCSA) | Cross-border flows **allowed by default** (Art. 15), and the law's definition of transfer includes remote access and viewing; "special nature" data (health, children, religion and similar) needs regulator permission (Art. 16) | Governed tags for special-nature data; ABAC masks |
| Qatar Central Bank (QCB) Cloud Computing Regulation (FINS) | In force | QCB approval required before cloud use | **Personally identifiable and financial information must be processed inside Qatar**, a true localization rule for QCB-regulated firms | In-country region availability needs checking; account and workspace separation |
| South Africa POPIA s.72 | In force | Health-information regulations (2025) | Transfers abroad only with substantially similar protection, consent, or contractual necessity; offshore cloud, support access and group access all count; health regulations add a notice requirement | Region choice, Geo enforcement, contracts; South Africa sits in the Middle East and Africa Geo |

### 3b. Texas

| Regime | Status | Key dates | Access-control relevance | Primary UC controls |
|---|---|---|---|---|
| TDPSA (Bus. & Com. Code ch. 541) | In force | Since Jul 1, 2024; HB 149 amended processor duties for AI systems Jan 1, 2026 | Sensitive data needs opt-in consent; data protection assessments; 45-day response to consumer requests; up to $7,500 per violation; 30-day cure period | Data Classification + governed tags (`class.*`), consent-flag row filters, purge |
| TRAIGA (HB 149) | In force | Jan 1, 2026 | Prohibited AI uses; healthcare providers must disclose AI use; safe harbor for following the NIST AI RMF; penalties up to $200K per violation that can't be cured | AI guardrails / service policies, audit logs, documented model inventory |
| HB 300 (Medical Records Privacy) (HLS) | In force | Since Sep 1, 2012 | Broader than HIPAA's definition of covered entity; training; no sale of PHI; electronic records access within 15 business days | ABAC masks on PHI, audit logs |
| **SB 1188 (HLS)** | **In force** | Effective Sep 1, 2025; **US storage required from Jan 1, 2026** | **EHRs physically kept in the US**, including cloud, backups and subcontractors; access limited to treatment, payment and operations | US regions only, workspace binding, cross-Geo off, ABAC purpose-based filters, DR region check |
| **Texas Genomic Act of 2025 (HB 130; H&S Code ch. 174) (HLS)** | In force | Sep 1, 2025; **annual certification to the AG due Dec 31** | Genomic data **may not be stored in a foreign-adversary country** and non-open genomic data **must be inaccessible to anyone located in one**; ban on foreign-adversary sequencers and software; $10,000 per violation plus a **private right of action** | ABAC deny by user location (identity attribute `country`) and by request context, workspace binding, network/IP access lists, audit logs as certification evidence |
| Gov. Code §2262.056 (state contracts) | In force | — | Notice to the Legislative Budget Board before approving certain contract assignments where sensitive personal information is stored, processed or **accessed in a foreign country** | Contract evidence; residency and access logs |
| Identity Theft Enforcement & Protection Act (Bus. & Com. Code ch. 521) | In force | AG-notice threshold and 30-day deadline from SB 768 (Sep 1, 2023) | Duty to keep reasonable procedures for sensitive personal information (§521.052). Breach notice to individuals **within 60 days**; to the AG **within 30 days if 250+ Texans** are affected. $2,000–$50,000 per violation, plus up to $250,000 per breach for failing to notify | Audit logs and lineage to scope a breach quickly; Data Classification to know which tables hold sensitive personal information |
| CUBI: biometric identifiers (Bus. & Com. Code §503.001) | In force; amended by HB 149 (Jan 1, 2026) | Meta $1.4B (2024) and Google $1.375B (2025, broader claims) settlements | Notice + consent before capture; no sale or disclosure except as allowed; destroy within 1 year after the purpose ends; **$25,000 per violation**. HB 149: a public image ≠ consent; AI-training exception **unless used to uniquely identify a person** | `class.*` / governed `biometric` tag; masks; retention jobs + purge |
| Medical Records Privacy Act: detail (H&S Code ch. 181) (HLS) | In force | — | Training within **90 days of hire**, signed confirmation kept 6 years (§181.101); **no sale of PHI** (§181.153); notice + **separate authorization for each electronic disclosure** outside treatment/payment/operations (§181.154); penalties $5K / $25K / $250K per violation, up to **$1.5M a year** for a pattern (§181.201) | Purpose-based row filters; audit of disclosures; Delta Sharing limited to TPO recipients |
| Insurance Code ch. 601 / 602 (FINS / payers) | In force | — | Ch. 601 applies GLBA privacy to insurers ($3K per violation, $250K for a pattern). Ch. 602 covers health information held by insurers and HMOs that **aren't HIPAA covered entities**: authorization required (valid up to 24 months) unless one of the §602.053 insurance functions applies | ABAC on `data_category=health`, policy-function mapping table |
| Data Broker Act (**now Bus. & Com. Code ch. 510**, formerly ch. 509) | In force; amended by SB 2121 / SB 1343 (Sep 1, 2025) | Annual registration with the Secretary of State | Broader definition (data not collected directly from the individual); applies if >50% of revenue or >50,000 individuals; **written security program with access controls and revoking access for departed staff** (§510.007) | RBAC least privilege, deprovisioning through identity-provider sync, audit logs |
| TX-RAMP (**now Gov. Code §2063.408**, formerly §2054.0593) (Public sector) | In force | DIR Program Manual v4.0 (2026) | State agencies, universities and community colleges **can't sign or renew cloud contracts unless the vendor has TX-RAMP certification**: Provisional (12 months), Level 1 or Level 2; **certification is per service**; GovRAMP/FedRAMP reciprocity | Databricks on AWS: **TX-RAMP Level 2 (TX1136667)**; see 3c.4 for other clouds |
| Lone Star Infrastructure Protection Act (Bus. & Com. Code ch. 117; Gov. Code §2275.0102, formerly §2274.0102) | In force; SB 2368 enforcement (Sep 1, 2025) | PUC penalty up to **$1M per violation** for the electric grid | **No agreement giving China/Iran/North Korea/Russia-linked companies direct or remote access to critical infrastructure** (communications, cybersecurity systems, grid, water, hazardous waste) | Network controls, identity-provider country attributes, vendor-access reviews |
| SB 2610: cybersecurity safe harbor | In force | Sep 1, 2025 | Businesses with **under 250 employees** that run a recognized-framework program are protected from exemplary damages after a breach; not immunity | Document controls mapped to the framework (NIST CSF and similar) |
| SB 1964: state agency AI | In force | Sep 1, 2025 | DIR AI code of ethics, impact assessments for high-scrutiny AI systems, disclosure of public-facing AI | AI Gateway / service policies, model inventory, audit logs |
| SB 2420 App Store Accountability Act / HB 18 SCOPE Act (minors) | In force while litigated | SB 2420 Jan 1, 2026 (5th Cir. stay of injunction); HB 18 (2023) partly enjoined, rehearing en banc | Age signals and minors' data restrictions | Governed tag `minor=true`; masks / filters |

### 3b.1 Texas deep dive: access from outside the US

**Question:** if data is stored and processed in the US, does access by someone outside the US still count?

**Short answer:** Under SB 1188, **US storage and US processing meet the "physically maintained" requirement on its face.** The statute **does not explicitly ban** an authorized person outside the US from viewing a US-hosted record. It does create real risk once the access leaves any copy outside the US. The Texas Genomic Act is stricter: access from a foreign-adversary country is **explicitly prohibited**.

SB 1188 sets two separate tests:

1. **Where the record lives (§183.002(a)).** EHRs containing patient information must be physically maintained in the US or a US territory. This covers records held by third-party, subcontracted and cloud facilities, and the text extends to technology through which information can be "retrieved, accessed, or transmitted." "Physically maintained" is **not defined**.
2. **Who may access (§183.002(b)).** Access is limited to people who need the information for their job duties related to treatment, payment or health care operations. Open data is exempt but **not defined**. This subsection **puts no geographic limit on the person accessing**. The Senate Research Center analysis describes the bill as requiring US-based storage while allowing practitioner access subject to safeguards.

How common access patterns likely fit (a textual reading, not legal advice):

| Pattern | Likely treatment |
|---|---|
| US region primary, US backups, US DR, US processing | Meets §183.002(a) |
| Authorized offshore user views records in a US-hosted app (for example a Databricks SQL / AI/BI session) and **nothing persists offshore** | **Not explicitly prohibited, but unsettled** |
| Offshore user downloads, exports, prints, screenshots or syncs to a local drive | **High risk**: creates an offshore copy |
| Offshore caches, temp files, logs, telemetry or support tooling containing patient data | High risk: could count as offshore maintenance |
| Offshore vendor processes in its own foreign environment, or data sent to a non-US AI or Designated Service | High risk; applies directly to cross-Geo processing |
| Offshore user sees only de-identified data or open data | Likely outside §183.002(b), if de-identification holds up |
| Person located in a foreign-adversary country reads **genomic** data | **Prohibited** under the Texas Genomic Act (§174.007) |

Federal overlay: the **DOJ Data Security Program (28 CFR 202)** already treats access by countries of concern through vendor, employment or investment relationships as a regulated transaction for bulk sensitive data, *even if the data stays in the US*. Health and genomic ("omic") data are covered categories.

How Unity Catalog can enforce a conservative position:
- **Where data lives:** US regions only for primary, backup and DR; workspace-catalog binding to US workspaces; "Enforce data processing within workspace Geography" left **on** so Designated Services don't run cross-Geo.
- **Who can access from where:**
  - IP access lists or private connectivity to keep sessions on approved networks.
  - ABAC row filters or column masks keyed on the identity attribute `country`.
  - For genomic tables, a policy tagged `data_category=genomic` that blocks users whose `country` is in the foreign-adversary list.
  - **Caveat:** identity attributes say where the identity provider *says* a user is based. They don't detect where a session is coming from. Pair them with network controls.
- **Stopping offshore copies:** turn off or limit results download and export for SB 1188-tagged catalogs. Stop sharing those catalogs to non-US recipients via OpenSharing. Check that notebooks, dashboards and Genie Agents don't sync results to endpoints.
- **Purpose:** a treatment/payment/operations mapping-table row filter, so access needs a documented purpose as well as a role.
- **Evidence:** audit logs (`system.access.audit`) showing source IP and who accessed which tagged tables, as supporting material for the Genomic Act's annual certification.

**Customer obligation: not satisfied by configuration alone.** Whether view-only offshore access is acceptable under SB 1188 is a question for Texas health-privacy counsel. The conservative position many organizations will take is **US-only storage, US-only processing and US-only access** for Texas EHR data.

### 3c. Other US states

#### Data localization and foreign-adversary rules (the "where can data live / who can access from where" laws)

| State law | Citation | Status | What it says | Interpretation note |
|---|---|---|---|---|
| Florida EHR localization (HLS) | Fla. Stat. §408.051(3) (SB 264, 2023) | In force since Jul 1, 2023 | Providers using certified EHR technology must keep **all patient information stored offsite** (cloud, third party, subcontractor) **physically in the continental US, a US territory or Canada**. Chapter 408 licensees must **attest under penalty of perjury** at licensure and renewal | Like Texas, it regulates storage, not who accesses. **Canada is allowed in Florida but not Texas.** It says "continental" US, so check whether Hawaii or Alaska regions count before relying on them |
| Florida SB 264 (state contracts) | Ch. 2023-33 | In force | Limits government contracts with China-linked entities that would give access to personal identifying information | Public sector |
| Montana Genetic Information Privacy Act (HLS) | SB 163 (2025) | In force Oct 1, 2025 | Genetic, **neurotechnology** and some biometric data of Montana residents can't be transferred or stored outside the US **without consent**; adds OFAC / foreign-adversary limits | The only US state law found requiring **US-only storage of a data category with a consent override** |
| Utah genomic security (HLS) | HB 182 (2026); Utah Code 26B-2 | Enacted; main prohibitions **Jan 1, 2028** | Bans storing, or **remote access to**, non-open genetic sequencing data from inside foreign-adversary countries; bans certain sequencers | Same pattern as the Texas Genomic Act |
| Vermont genetic privacy (HLS) | H.639 / Act 135 (2026) | In force Jul 1, 2026 | Direct-to-consumer genetic testing companies: transfer or storage outside the US **only with express consent**; warrant or consent needed for government access | |

**There are no broad US state laws requiring all personal data to stay in the country.** Localization appears only for health records (FL, TX), genetic, neural and biometric data (MT, TX, UT, VT), critical infrastructure (TX), and public-sector or Medicaid contracts.

#### Consumer health data (non-HIPAA)

| Law | Citation | Status | Key access-control points |
|---|---|---|---|
| Washington My Health My Data | RCW 19.373 | In force Mar 31, 2024; **private right of action** | Covers inferred health data; **separate consent** to collect and to share; employee and processor access limited to what's necessary; signed authorization to sell, kept 6 years; geofencing ban; deletion must reach processors |
| Nevada SB 370 | NRS 603A.400–.550 | In force Mar 31, 2024 | Close to Washington's law; AG enforcement |
| Connecticut CTDPA health provisions | Conn. Gen. Stat. §§42-515–42-526 (+ PA 26-64) | In force Oct 1, 2023; amended Oct 1, 2026 | Health-data rules apply **regardless of revenue or volume thresholds** |
| Maryland MODPA | — | In force (provisions from Apr 1, 2026) | **Data minimization is strictly necessary**; ban on selling sensitive data |
| Vermont Data Privacy and Online Surveillance Act | S.71 / Act 145 | Enacted Jun 16, 2026; **effective Jan 1, 2028** | Includes consumer health data provisions |
| New York Health Information Privacy Act | S.9269 / A.10357 | **Pending**: delivered to the Governor Dec 8, 2026 (prior version vetoed Dec 19, 2025) | Would require consent or a "necessary purpose" for health data, including inferred data |
| California CMIA (HLS) | Civ. Code §56 et seq. | In force | Authorization: 14-point type, signed, expires; §56.181 rules for direct-to-consumer genetic testing |

#### Biometric and genetic privacy (litigation risk)

| Law | Status | Key points |
|---|---|---|
| Illinois BIPA (740 ILCS 14) | In force; PA 103-0769 (Aug 2, 2024) | **Private right of action**: $1,000 (negligent) / $5,000 (reckless or intentional). Repeated collection by the same method from the same person = **one violation** |
| Illinois GIPA (410 ILCS 513) | In force | $2,500 / $15,000 per violation; active 2026 class actions (Tempus AI, Invitae/Labcorp, DNA Diagnostic Center) |
| ~22 states with standalone genetic privacy laws | Counts vary by method | 2025–26 additions or expansions: MT, TX, CT, RI, SD, VT, UT |

#### Comprehensive state privacy laws

- In force by 2026: California, Colorado, Connecticut, Delaware, Florida (narrow scope), Indiana, Iowa, Kentucky, Maryland, Minnesota, Montana, Nebraska, New Hampshire, New Jersey, Oregon, Rhode Island, Tennessee, **Texas**, Utah, Virginia.
- Coming: Oklahoma and Louisiana (Jan 1, 2027), Alabama (May 1, 2027), Vermont (Jan 1, 2028).
- California extras:
  - CCPA risk assessments from Jan 1, 2026; ADMT rules from Jan 1, 2027; filings due Apr 1, 2028.
  - Delete Act / **DROP**: data brokers must check it **every 45 days** from Aug 1, 2026, and re-delete every 30 days.
- Colorado: the AI Act was **repealed and replaced** by the ADMT Act (SB 26-189), effective Jan 1, 2027, with rules from Jan 14, 2027.

#### Financial services and insurance (FINS)

| Law | Status | Key access-control points |
|---|---|---|
| NYDFS 23 NYCRR 500 | In force | §500.7: least privilege, fewer privileged accounts, **annual access review** (from May 1, 2025), prompt deprovisioning, **PAM + privileged-activity monitoring for Class A**. MFA and asset inventory from Nov 1, 2025 |
| NAIC Insurance Data Security Model Law #668 | Adopted by **27 states + Puerto Rico** (NAIC map, Oct 8, 2026) | Written security program, risk assessment, third-party oversight, 72-hour notice to the commissioner (in the model law) |

#### State AI and automated-decision laws touching data access

| Law | Status |
|---|---|
| Illinois Human Rights Act AI amendment (PA 103-0804, HB 3773 of the 103rd General Assembly) | In force Jan 1, 2026: no discriminatory AI in employment decisions; **no ZIP code as a proxy**; notice required |
| California SB 53 (frontier AI) / AB 2013 (training-data disclosure) | Both in force Jan 1, 2026 |
| NYC Local Law 144 | In force since 2023: bias audit + notice for automated hiring tools |
| Utah AI Policy Act | In force; **set to expire Jul 1, 2027** unless renewed |

### 3c.1 US federal

#### Health (HLS)

| Rule | Citation | Status | Access-control point |
|---|---|---|---|
| HIPAA Security Rule (current) | 45 CFR 164 Subpart C | In force | Access controls (§164.312(a)), audit controls, workforce clearance, minimum necessary (Privacy Rule). **HIPAA has no rule on where data must be located**; offshore storage is handled through the risk analysis and the BAA |
| HIPAA Security Rule overhaul | NPRM 90 FR 898 (Jan 6, 2025) | **Not final**; on the long-term agenda, projected Jul 2027 | Would require MFA, encryption, asset inventory and annual penetration tests |
| HIPAA Privacy Rule 2026 final rule | Published Nov 19, 2026 | Effective Jan 19, 2027; **compliance Jul 19, 2027** | Right of access within **15 days** (was 30); new care-coordination disclosures to community organizations |
| 2024 reproductive health rule | *Purl v. HHS* (N.D. Tex., Jun 18, 2025) | **Mostly vacated** | The attestation requirement is gone; the Part 2 notice changes survived |
| 42 CFR Part 2 (substance use disorder records) | 2024 final rule | **Compliance from Feb 16, 2026** | One consent for treatment/payment/operations; **separate consent for SUD counseling notes**; HIPAA-style breach notification. **Data segmentation isn't required, but tagging Part 2 data is the only way to enforce the consent differences** |
| FTC Health Breach Notification Rule | 16 CFR 318 (amended Jul 29, 2024) | In force | Non-HIPAA health apps; an **unauthorized disclosure counts as a breach**; 60-day notice for 500+ people |
| Information blocking | 45 CFR 171; HTI-1 | In force | Developers and HIEs: up to **$1M per violation**; providers: CMS payment disincentives. **Restricting access needs a documented exception, so too much restriction is also a compliance risk** |
| CMS Interoperability & Prior Authorization (CMS-0057-F) | Final rule | Processes and metrics from Jan 1, 2026; **APIs from Jan 1, 2027** | Provider Access and Payer-to-Payer FHIR APIs (patients can opt out or must opt in) |
| Medicare Advantage / Part D offshore rules | CMS contract requirements | In force | Offshore subcontractors handling beneficiary PHI must be reported and attested |

#### Financial (FINS)

| Rule | Status | Access-control point |
|---|---|---|
| GLBA / FTC Safeguards Rule (16 CFR 314) | In force | §314.4(c): **review who has access**, least privilege, **MFA for anyone accessing customer information**, encryption at rest and in transit, oversight of service providers; notify the FTC within 30 days for 500+ consumers |
| SEC Regulation S-P amendments | Compliance Dec 3, 2025 (large) / Jun 3, 2026 (small) | Incident response program; customer notice within **30 days**; service providers must notify within **72 hours** |
| CFPB §1033 open banking | **Compliance dates stayed** (Forcht Bank, Oct 29, 2025); being reconsidered | Third-party authorization and data-use limits; build for readiness, don't plan to fixed dates |

#### National security, export control and foreign access

| Rule | Citation | Status | **Access-from-abroad rule** |
|---|---|---|---|
| DOJ Data Security Program | 28 CFR 202 | In force (Apr 8, 2025; due diligence and audits Oct 5, 2025) | Countries of concern: China (including HK/Macau), Cuba, Iran, North Korea, Russia, Venezuela. **Vendor, employment and investment arrangements that give *access* count, even if data stays in the US.** Covers bulk human 'omic, health, financial, biometric and precise geolocation data and government-related data, **including de-identified or encrypted data** in some cases. Restricted transactions must meet CISA security requirements |
| PADFAA | 15 U.S.C. §9901 | In force (Jun 24, 2024); **FTC warning letters to 13 data brokers in Feb 2026** | Data brokers can't sell or **give access** to sensitive data to foreign-adversary countries or entities they control; up to $53,088 per violation |
| EAR deemed export | 15 CFR 734.13, 734.18(a)(5) | In force | **Letting a foreign person see controlled technology, even inside the US, is an export.** End-to-end encrypted storage (FIPS 140, NIST key management, not in a D:5 country) is not a release; **plaintext access is** |
| ITAR | 22 CFR 120.54–120.55 | In force | The same encryption carve-out applies. Handing over keys or passwords ("access information") so an unauthorized foreign person can read plaintext **is a release**. The DDTC cloud FAQ example has US-only servers **administered only by US persons** |
| CMMC / DFARS 252.204-7012 | 32 CFR 170 | Phase 1 since Nov 10, 2025; **Phase 2 suspended Jul 13, 2026** | NIST 800-171 Rev 2 (110 controls); cloud must be **FedRAMP Moderate or equivalent** |
| IRS Publication 1075 (federal tax information) | — | In force | **The strictest onshore rule found: FTI can't be accessed by personnel outside US legal jurisdiction**, and all storage and backups must be onshore; offshore cloud-admin access is a critical finding |
| CJIS Security Policy v6.0 | Dec 27, 2024 | In force | **Access-based**: fingerprint checks for anyone with unescorted access to *unencrypted* criminal justice information. No blanket US-location rule, but customer-held keys can take the provider out of scope |
| Medicaid | 42 CFR 431 Subpart F | In force | **42 CFR 434.38 is removed/reserved, so don't cite it.** Location rules come from each state's Medicaid contract |

#### Children and federal policy

- **COPPA amended rule** (16 CFR 312): compliance from **Apr 22, 2026**. Separate parental consent for third-party disclosure; retention limits; biometrics are personal information.
- **Federal preemption: Watch.**
  - EO 14365 (Dec 11, 2025) doesn't override state laws itself, and the March 20, 2026 framework is only a recommendation.
  - *xAI & US v. Weiser* is suspended after Colorado replaced its law.
  - Privacy bills (SECURE Data Act H.R. 8413, S. 4211, S. 5594) are stalled, and the **119th Congress ends Jan 3, 2027**.

### 3c.2 US comparison: where data can live, and who can access it from where

| Law | Storage location rule | Access location rule | Data in scope |
|---|---|---|---|
| Texas SB 1188 | **US / territories** | None stated; access limited by purpose (treatment/payment/operations) | EHRs |
| Florida §408.051(3) | **Continental US, territories, Canada** | None stated | Offsite patient info (certified EHR users) |
| Texas Genomic Act | Not in a foreign-adversary country | **Not accessible to persons located in one** | Non-open genomic data |
| Utah HB 182 | Not in a foreign-adversary country | **No remote access from one** (2028) | Genetic sequencing data |
| Montana SB 163 | **US only unless consent** | — | Genetic, neural, some biometric |
| Vermont Act 135 | **US only unless express consent** | — | Direct-to-consumer genetic data and samples |
| Texas ch. 117 / §2275.0102 | — | **No direct or remote access for foreign-adversary-linked companies** | Critical infrastructure |
| DOJ 28 CFR 202 | — | **No access by countries of concern** through vendor, employment or investment arrangements | Bulk sensitive and government-related data |
| PADFAA | — | No sale or access to foreign-adversary countries or the entities they control | Sensitive data held by data brokers |
| EAR / ITAR | Encrypted storage OK if conditions met (ITAR: not in prohibited countries) | **Foreign-person plaintext access = export** | Controlled technology and technical data |
| IRS Pub 1075 | **Onshore only** | **No access from outside US jurisdiction** | Federal tax information |
| HIPAA | No location rule | No location rule (risk-based) | PHI |

**What this means for the guide:** in the US, "where data is stored" and "who is allowed to access it from where" are **separate legal tests**. Unity Catalog covers them with different controls:
- **Storage:** region, workspace binding and Geo enforcement.
- **Access location:** network controls plus an ABAC `country` attribute (or a `us_person` attribute through a mapping table, since US-person status isn't one of the nine identity attributes).
- **Purpose:** mapping-table row filters.

### 3c.3 Renumbered statutes: cite the current number

| Old citation (still seen in contracts and blogs) | Current citation |
|---|---|
| Tex. Gov. Code §2054.0593 (TX-RAMP) | **§2063.408** (HB 150, Sep 1, 2025) |
| Tex. Bus. & Com. Code ch. 509 (Data Brokers) | **ch. 510** (HB 1620, Sep 1, 2025); ch. 509 is now the SCOPE Act |
| Tex. Gov. Code §2274.0102 (critical infrastructure) | **§2275.0102** (2023) |
| Tex. Bus. & Com. Code ch. 113 (Lone Star) | **ch. 117** (2023) |
| Colorado SB 24-205 (AI Act) | **Repealed and replaced by SB 26-189** |
| 42 CFR 434.38 (Medicaid offshore) | **Removed/reserved; don't cite** |
| Illinois "HB 3773" for AI in employment | **PA 103-0804** (103rd GA); HB 3773 in the 104th GA is an unrelated bill |

### 3c.4 Databricks certification status: TX-RAMP and FedRAMP (checked Dec 18, 2026)

*Recheck before relying on this: the FedRAMP Marketplace, the DIR TX-RAMP certified products list and the Databricks Trust Center are the authoritative sources.*

#### FedRAMP

| Offering | FedRAMP package | Level | Status | Regions / scope |
|---|---|---|---|---|
| Databricks on AWS US East/West (commercial) | FR1834740315 | **Class C (formerly Moderate)** | Authorized; certified Sep 29, 2022 | us-east-1, us-east-2, us-west-1, us-west-2. **Serverless only in us-east-1 / us-west-2**; us-east-2 / us-west-1 are classic compute only |
| Databricks on AWS GovCloud | FR2324740262 | **Class D (formerly High)** | Authorized (agency); certified Feb 26, 2025 | us-gov-west-1. **DoD IL5 provisional authorization** (Nov 2024) is separate and not listed on the FedRAMP Marketplace |
| Databricks on Azure Commercial | FR2525247858 | **Class D (formerly High)** | Authorized (agency, Rev5); certified Jan 16, 2026 | eastus, eastus2. Serverless base environment v5+ required |
| Azure Government (new environment) | — | Class D + IL5 being pursued | **Beta (announced Nov 17, 2026); authorization expected early 2027** | Not yet authorized. The older Azure Government footprint was covered under Microsoft's FedRAMP High |
| Databricks on GCP | — | — | **No FedRAMP authorization** | — |

Requirements on every authorized offering:
- The **compliance security profile** must be on, with the matching standard selected.
- **Only the features marked available** for that standard and region (Regional support for features) are in scope. Check each feature.
- **Databricks Marketplace is excluded** from FedRAMP, IL5 and similar authorizations.
- Customer-defined fields (workspace, job and tag names) may sit outside the compliance boundary, so don't put sensitive data in them.

#### TX-RAMP

| Service | Public evidence |
|---|---|
| Databricks on AWS (commercial) | **Level 2, certification ID TX1136667** (SaaS track), from a copy of the DIR certified-products list; DIR's list was last updated Oct 13, 2026 |
| Databricks on AWS GovCloud | Not confirmed publicly |
| Azure Databricks (commercial) | Not confirmed publicly |
| Azure Databricks (Government) | Not confirmed publicly |
| Databricks on GCP | Not found on the DIR list |

How to talk about TX-RAMP:
- Level 2 is the level generally needed for confidential agency data or moderate/high-impact systems, but **the agency decides which level it needs**.
- Certification is **per cloud service**, so quote the specific service and ID.
- Being on a DIR contract (DIR-CPO-5687, DIR-CPO-6151) **is not the same as TX-RAMP certification**.
- Don't describe TX-RAMP as a standard you can select in the compliance security profile unless current Databricks documentation lists it.

#### Azure: workspace admin inheritance

On Azure Databricks, **Entra Global Administrators and Azure Owner/Contributor roles on the workspace resource can become Databricks workspace admins**. Removing the Azure role doesn't necessarily remove Databricks admin membership, so review it separately. `RestrictWorkspaceAdmins` limits what admins can do, not who becomes one. This matters for any regulated Azure workload, including TX-RAMP environments.

The RBAC best practice for Azure:
- Lock down Azure RBAC and Entra privileged roles on the workspace resource.
- Manage admin membership through a customer-controlled group.
- Audit additions to `admins` in `system.access.audit`.

### 3d. Other global

| Regime | Status | Key dates | Relevance |
|---|---|---|---|
| India DPDP Rules 2025 | Phasing in | Rule 4 Nov 13, 2026; **main obligations May 13, 2027** | Safeguards, erasure, duties of Significant Data Fiduciaries |
| China PIPL | In force | Cross-border certification route Jan 1, 2026 | Outbound transfers need assessment, standard contract or certification; Mainland China is its own Geo |
| Brazil LGPD | In force | ANPD SCCs required; EU recognized as adequate (Res. 32/2026) | Transfers |
| Australia Privacy Act | Phasing in / Pending | Automated-decision transparency Dec 10, 2026; tranche 2 not enacted | Disclosures |
| Canada: PIPEDA / Bill C-36 | In force / Pending | C-27 died; **C-36 (Protecting Privacy and Consumer Data Act) introduced Jun 15, 2026, at second reading** | As introduced, C-36 would require a **PIA before any transfer outside Canada**; PIPEDA accountability rules apply today |
| Québec Law 25 (private sector, s.17) | In force | — | **A PIA plus a written agreement are required before data leaves Québec**, including to cloud processors elsewhere in Canada; there is no list of approved countries |
| Japan APPI | In force; 2026 amendment enacted | Promulgated Jul 17, 2026; takes effect within 2 years by Cabinet Order | Art. 28 transfers: consent, an adequate country, or a recipient with an equivalent protection system; the amendment doesn't change transfer rules |
| South Korea PIPA Art. 28-8 | In force | Consolidated text in force Sep 11, 2026 | **Transfer is defined to include access from abroad**; specific legal bases required; the regulator (PIPC) can suspend transfers |
| Singapore PDPA s.26 | In force | — | Comparable-protection obligation; enforceable contracts, BCRs or APEC CBPR certification |

## 4. Patterns for the best-practice guide

1. **Write once, apply by attribute.** State-by-state and country-by-country rules are best handled by governed tags (`jurisdiction`, `sensitivity`, `data_category`) plus identity attributes, not one group per region.
2. **Residency is decided by architecture, not ABAC.** Region choice, workspace-catalog binding, cross-Geo enforcement and DR region all have to line up. ABAC controls who sees data; it doesn't control where data lives.
3. **Purpose-based access (treatment / payment / operations; need-to-use)** recurs in SB 1188, My Health My Data, DORA and HIPAA. Model it as a policy driven by a mapping table or context attribute.
4. **Deletion has to be provable.** Deletion vectors mean `DELETE` isn't enough; `REORG … APPLY (PURGE)` + `VACUUM` must be part of the runbook.
5. **Evidence is a deliverable.** DORA, NYDFS, CCPA and TDPSA assessments all expect access reviews and policy inventories. Use system tables + SHOW EFFECTIVE POLICIES. DENY policies don't show up in SHOW GRANTS.
6. **AI governance is joining access control.** The EU AI Act, TRAIGA, CCPA ADMT and Colorado ADMT all point to service policies and GRANT policies on model, MCP and agent services.

## 5. Gaps and open questions

- Identity metadata is stored in the US plus workspace regions. Check current Databricks documentation on identity metadata residency before advising EU customers.
- SB 1188: "physically maintained" and "open data" are undefined, and offshore view-only access is unsettled. Legal review is needed. US-region serverless compute and Designated Services kept in-Geo appear consistent with the storage test.
- Access from abroad counts as a transfer in South Korea (PIPA), Qatar (PDPPL) and, for genomic data, Texas. That supports making **user location an ABAC input**, not only data location.
- Identity attributes record where the identity provider says a user is based, not where a session comes from. Location-based ABAC needs network controls (IP access lists, private connectivity) alongside it.
- Databricks region availability in Qatar for QCB-regulated customers needs checking per cloud (for example Azure Qatar Central) and per feature, since Designated Services are not offered in every Geo.
- TX-RAMP: AWS commercial is publicly confirmed at Level 2 (TX1136667). Confirm certification IDs and levels for Azure and AWS GovCloud against the official DIR list and the Databricks Trust Center.
- Florida §408.051(3) says "continental US": confirm with counsel whether non-continental US regions are acceptable.
- US-person status (needed for ITAR/EAR and IRS 1075) isn't one of the nine identity attributes. It needs a governed mapping table maintained by HR/security, used in ABAC row filters.
- Watch: NY HIPA (on the Governor's desk), CMMC Phase 2 restart, CFPB 1033 reconsideration, HIPAA Security Rule final, en banc ruling on Texas HB 18, Utah AI Act sunset (Jul 1, 2027).
- Tracking pending items: GDPR Digital Omnibus, CJEU C-703/25 P, HIPAA Security Rule final, Australia tranche 2, UAE Executive Regulations, Canada C-36, Japan APPI Cabinet Order date, federal preemption.

## Sources

### Databricks documentation
- [ABAC in Unity Catalog (GCP)](https://docs.databricks.com/gcp/en/data-governance/unity-catalog/abac)
- [ABAC requirements and limitations (GCP)](https://docs.databricks.com/gcp/en/data-governance/unity-catalog/abac/requirements)
- [Identity attributes (AWS)](https://docs.databricks.com/aws/en/admin/users-groups/identity-attributes/)
- [Identity attributes with account SCIM (AWS)](https://docs.databricks.com/aws/en/admin/users-groups/identity-attributes/provision-with-scim)
- [Identity attributes (GCP)](https://docs.databricks.com/gcp/en/admin/users-groups/identity-attributes/)
- [Identity attributes in ABAC (Azure)](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/abac/identity-attributes/)
- [Compliance security profile (GCP)](https://docs.databricks.com/gcp/en/security/privacy/security-profile)
- [HIPAA (GCP)](https://docs.databricks.com/gcp/en/security/privacy/hipaa)
- [Databricks Geos: Data residency (AWS)](https://docs.databricks.com/aws/en/resources/databricks-geos)
- [Databricks Geos: Data residency (GCP)](https://docs.databricks.com/gcp/en/resources/databricks-geos)
- [Designated Services (AWS)](https://docs.databricks.com/aws/en/resources/designated-services)
- [Delete records from Delta Lake tables (Azure)](https://learn.microsoft.com/en-us/azure/databricks/ldp/gdpr/)
- [FedRAMP Class C (formerly Moderate): AWS](https://docs.databricks.com/aws/en/security/privacy/fedramp)
- [FedRAMP Class D (formerly High): AWS GovCloud](https://docs.databricks.com/aws/en/security/privacy/fedramp-high)
- [FedRAMP Class D (formerly High): Azure Commercial](https://learn.microsoft.com/en-us/azure/databricks/security/privacy/fedramp-high-azure/)
- [FedRAMP Marketplace: Databricks on AWS US East/West](https://marketplace.fedramp.gov/products/FR1834740315/)
- [Databricks DoD IL5 on AWS GovCloud (press release)](https://www.databricks.com/company/newsroom/press-releases/databricks-achieves-authorization-dod-il5-aws-govcloud)
- [Texas DIR: TX-RAMP certified cloud products](https://dir.texas.gov/resource-library-item/tx-ramp-certified-cloud-products)
- [TX-RAMP certified list copy (Databricks on AWS, TX1136667)](https://it.scribd.com/document/811779923/TX-RAMP-Certified-Cloud-Products-6-26-1)
- [DIR-CPO-5687 contract](https://dir.texas.gov/contracts/dir-cpo-5687)

### Texas
- [TDPSA: Texas AG](https://www.texasattorneygeneral.gov/consumer-protection/file-consumer-complaint/consumer-privacy-rights/texas-data-privacy-and-security-act)
- [Bus. & Com. Code §541](https://statutes.capitol.texas.gov/GetStatute.aspx?Code=BC&Value=541.153)
- [HB 149 (TRAIGA) enrolled text](https://capitol.texas.gov/tlodocs/89R/billtext/html/HB00149F.HTM)
- [HB 300 bill summary](https://capitol.texas.gov/billlookup/BillSummary.aspx?Bill=HB300&LegSess=82R)
- [SB 1188 enrolled text](https://capitol.texas.gov/tlodocs/89R/billtext/pdf/SB01188F.pdf)
- [Health & Safety Code ch. 183](https://statutes.capitol.texas.gov/?artSec=183.005&chapter=HS.183&code=HS&tab=1)
- [SB 1188 enrolled bill analysis: Senate Research Center](https://capitol.texas.gov/tlodocs/89R/analysis/pdf/SB01188F.pdf)
- [Health & Safety Code ch. 174: Texas Genomic Act](https://tcss.legis.texas.gov/resources/HS/htm/HS.174.htm)
- [Texas AG: Genomic Act certification](https://www.texasattorneygeneral.gov/es/node/270606)
- [Gov. Code ch. 2262](https://tcss.legis.texas.gov/resources/GV/htm/GV.2262.htm)
- [Texas AG: data breach reporting](https://www.texasattorneygeneral.gov/consumer-protection/data-breach-reporting)
- [Bus. & Com. Code §521.052](https://statutes.capitol.texas.gov/GetStatute.aspx?Code=BC&Value=521.052)
- [Bus. & Com. Code §503.001 (CUBI)](https://statutes.capitol.texas.gov/?artSec=503.001&chapter=BC.503&code=BC&tab=1)
- [Texas AG: Meta $1.4B settlement](https://oag.state.tx.us/news/releases/attorney-general-ken-paxton-secures-14-billion-settlement-meta-over-its-unauthorized-capture)
- [Texas AG: Google $1.375B settlement](https://oag.state.tx.us/news/releases/attorney-general-ken-paxton-secures-historic-1375-billion-settlement-google-related-texans-data)
- [Health & Safety Code ch. 181](https://tcss.legis.texas.gov/Docs/HS/htm/HS.181.htm)
- [Insurance Code ch. 601](https://tcss.legis.texas.gov/resources/IN/htm/IN.601.htm)
- [Insurance Code ch. 602](https://tcss.legis.texas.gov/resources/IN/htm/IN.602.htm)
- [Bus. & Com. Code ch. 510: Data Brokers](https://tcss.legis.texas.gov/resources/BC/htm/BC.510.htm)
- [SB 2121 enrolled](https://capitol.texas.gov/tlodocs/89R/billtext/html/SB02121F.HTM)
- [TX-RAMP Program Manual 4.0](https://dir.texas.gov/sites/default/files/2026-02/TX-RAMP%20Program%20Manual%204.0.pdf)
- [Gov. Code §2063.408](https://statutes.capitol.texas.gov/?artSec=2063.409&chapter=GV.2063&code=GV&tab=1)
- [Bus. & Com. Code ch. 117](https://statutes.capitol.texas.gov/Docs/BC/htm/BC.117.htm)
- [SB 2368 enrolled](https://capitol.texas.gov/tlodocs/89R/billtext/html/SB02368F.htm)
- [HB 150: Texas Cyber Command](https://capitol.texas.gov/tlodocs/89R/billtext/html/HB00150F.HTM)
- [SB 2610 enrolled](https://capitol.texas.gov/tlodocs/89R/billtext/html/SB02610F.htm)
- [SB 1964 bill summary](https://capitol.texas.gov/billlookup/BillSummary.aspx?Bill=SB1964&LegSess=89R)
- [5th Cir.: SB 2420 stay](https://www.ca5.uscourts.gov/opinions/pub/26/26-50001-CV0.pdf)
- [5th Cir.: HB 18 en banc order](https://www.ca5.uscourts.gov/opinions/pub/25/25-50096-CV1.pdf)
- [15 CFR §791.4: foreign adversaries](https://www.law.cornell.edu/cfr/text/15/791.4)

### EMEA
- [Regulation (EU) 2026/1744: AI Digital Omnibus](https://eur-lex.europa.eu/legal-content/EN/TXT/?qid=1783592328224&uri=CELEX:32026R1744)
- [AI Act policy page](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)
- [Digital Omnibus procedure 2025/0360(COD)](https://eur-lex.europa.eu/procedure/EN/2025_360)
- [Council position, Oct 21, 2026](https://www.consilium.europa.eu/en/press/press-releases/2026/10/21/digital-rulebook-council-agrees-position-to-simplify-data-protection-privacy-and-cyber-reporting-rules/)
- [EU–US data transfers](https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/eu-us-data-transfers_en)
- [CJEU C-703/25 P](https://infocuria.curia.europa.eu/tabs/redirect/juris/liste.jsf?language=en&num=C-703%2F25)
- [EHDS](https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en/)
- [Data Act explained](https://digital-strategy.ec.europa.eu/en/factpages/data-act-explained)
- [DORA Regulation 2022/2554](https://eur-lex.europa.eu/eli/reg/2022/2554/oj)
- [DORA RTS 2024/1774](https://eur-lex.europa.eu/eli/reg_del/2024/1774/oj/eng)
- [NIS2 transposition referrals](https://digital-strategy.ec.europa.eu/en/news/commission-refers-ireland-spain-france-and-netherlands-court-justice-failing-transpose-rules)
- [UK DUAA commencement regs](https://www.legislation.gov.uk/uksi/2026/82/made)
- [Swiss FADP](https://www.fedlex.admin.ch/eli/cc/2022/491/en)
- [UAE PDPL](https://ai.gov.ae/personal-data-protection-law/)

### US (other)
- [State privacy law tracker: Mayer Brown](https://www.mayerbrown.com/en/insights/resource-centers/cybersecurity-and-data-privacy-resource-center/state-privacy-law-tracker)
- [CPPA regulations](https://cppa.ca.gov/regulations/ccpa_updates.html)
- [Colorado SB 26-189](https://leg.colorado.gov/bills/SB26-189)
- [Washington RCW 19.373](https://app.leg.wa.gov/RCW/default.aspx?cite=19.373&full=true)
- [NYDFS 23 NYCRR 500](https://www.dfs.ny.gov/industry_guidance/cybersecurity/23_nycrr_part_500)
- [DOJ Data Security Program](https://www.justice.gov/nsd/data-security)
- [HHS HIPAA Security Rule](https://www.hhs.gov/hipaa/for-professionals/security/index.html)
- [EO 14365](https://www.whitehouse.gov/presidential-actions/2025/12/eliminating-state-law-obstruction-of-national-artificial-intelligence-policy/)
- [Florida SB 264 (2023) text](https://www.flsenate.gov/Session/Bill/2023/264/BillText/c2/PDF)
- [Montana SB 163 (2025)](https://files.lbr.cloud/public/2025-06/Montana-2025-SB163-Enrolled.pdf)
- [Utah Code 26B-2 genomic security](https://le.utah.gov/xcode/Title26B/Chapter2/C26B-2-S250_2026050620270501.pdf)
- [Vermont Act 135 (2026)](https://legislature.vermont.gov/Documents/2026/Docs/ACTS/ACT135/ACT135%20As%20Enacted.pdf)
- [Nevada NRS 603A](https://www.leg.state.nv.us/nRs/NRS-603A.html)
- [Connecticut Data Privacy Act: AG](https://portal.ct.gov/en/ag/sections/privacy/the-connecticut-data-privacy-act)
- [NY S.9269 (NY HIPA)](https://www.nysenate.gov/legislation/bills/2025/S9269)
- [Vermont S.71 / Act 145](https://legislature.vermont.gov/bill/status/2026/S.71)
- [Illinois PA 103-0769 (BIPA amendment)](https://ilga.gov/Legislation/publicacts/view/103-0769)
- [Illinois GIPA](https://ilga.gov/legislation/ilcs/fulltext?DocName=041005130K40)
- [Illinois PA 103-0804 (AI in employment)](https://www.ilga.gov/Legislation/publicacts/view/103-0804)
- [California CMIA §56.11](https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=56.11)
- [CPPA: DROP](https://cppa.ca.gov/regulations/drop.html)
- [California SB 53 signing](https://www.gov.ca.gov/2025/09/29/governor-newsom-signs-sb-53-advancing-californias-world-leading-artificial-intelligence-industry/)
- [NYC AEDT FAQ](https://www.nyc.gov/site/dca/businesses/faq-automated-employment-decision-tools.page)
- [NAIC Model #668 adoption map](https://content.naic.org/sites/default/files/legal-adoption-map-668-idsm.pdf)

### US federal
- [42 CFR Part 2 final rule fact sheet](https://www.hhs.gov/hipaa/for-professionals/regulatory-initiatives/fact-sheet-42-cfr-part-2-final-rule/index.html)
- [HIPAA Privacy Rule 2026 final rule](https://www.hhs.gov/hipaa/for-professionals/privacy/changes-support-coordinated-care-individual-engagement-reduce-regulatory-burdens-final-rule.html)
- [HHS regulatory initiatives (Purl status)](https://www.hhs.gov/hipaa/for-professionals/regulatory-initiatives/index.html)
- [FTC Health Breach Notification Rule](https://www.ftc.gov/news-events/news/press-releases/2024/04/ftc-finalizes-changes-health-breach-notification-rule)
- [ONC information blocking](https://healthit.gov/information-blocking)
- [CMS-0057-F fact sheet](https://www.cms.gov/newsroom/fact-sheets/cms-interoperability-prior-authorization-final-rule-cms-0057-f)
- [FTC Safeguards Rule guidance](https://www.ftc.gov/business-guidance/resources/ftc-safeguards-rule-what-your-business-needs-know)
- [SEC Regulation S-P final rule](https://www.sec.gov/files/rules/final/2024/34-100155.pdf)
- [CFPB personal financial data rights](https://www.consumerfinance.gov/personal-financial-data-rights/)
- [DOJ DSP compliance guide](https://www.justice.gov/opa/media/1396356/dl)
- [PADFAA: FTC](https://www.ftc.gov/legal-library/browse/statutes/protecting-americans-data-foreign-adversaries-act-2024-padfaa)
- [FTC PADFAA warning letters (Feb 2026)](https://www.ftc.gov/news-events/news/press-releases/2026/02/ftc-reminds-data-brokers-their-obligations-comply-padfaa)
- [EAR Part 734](https://www.bis.gov/regulations/ear/734)
- [ITAR encryption rule summary](https://deccs.pmddtc.state.gov/sys_attachment.do?sys_id=c05019c91b5de4102dc36311f54bcbe3)
- [DDTC cloud FAQ](https://www.pmddtc.state.gov/ddtc_public?id=ddtc_public_portal_faq_detail&sysparm_article=KB0010950)
- [DoD CMMC](https://dodcio.defense.gov/CMMC/About/)
- [IRS: cloud computing and FTI](https://www.irs.gov/privacy-disclosure/cloud-computing-environment)
- [CJIS Security Policy v6.0](https://le.fbi.gov/file-repository/cjis_security_policy_v6-0_20241227.pdf)
- [COPPA final rule amendments](https://www.ftc.gov/legal-library/browse/federal-register-notices/16-cfr-part-312-coppa-final-rule-amendments)

### Global
- [India DPDP Rules 2025](https://www.meity.gov.in/static/uploads/2025/11/53450e6e5dc0bfa85ebd78686cadad39.pdf)
- [China cross-border certification measures](https://www.cac.gov.cn/2025-10/17/c_1762449728720008.htm)
- [Brazil ANPD international transfers](https://www.gov.br/anpd/pt-br/assuntos/assuntos-internacionais/transferencia-internacional-de-dados)
- [Australia privacy reform consultation](https://consultations.ag.gov.au/rights-and-protections/privacy-reform/consult_view/)
- [OAIC automated-decision transparency](https://www.oaic.gov.au/news/media-centre/new-ai-transparency-rule-gives-australians-greater-control-over-their-data)
- [Canada Bill C-36: LEGISinfo](https://www.parl.ca/legisinfo/en/bill/45-1/c-36)
- [Québec private-sector privacy act (P-39.1)](https://www.legisquebec.gouv.qc.ca/en/pdf/cs/P-39.1.pdf)
- [Japan PPC: 2026 APPI amendment](https://www.ppc.go.jp/personalinfo/legal/r8kaiseihogohou/)
- [Korea PIPA Art. 28-8](https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029331979)
- [Singapore PDPC Key Concepts guidelines](https://www.pdpc.gov.sg/-/media/Files/PDPC/PDF-Files/Advisory-Guidelines/AG-on-Key-Concepts/Advisory-Guidelines-on-Key-Concepts-in-the-PDPA-17-May-2022.pdf)
- [South Africa POPIA](https://www.treasury.gov.za/comm_media/press/2021/2021091401%20POPI%20Act%204%20of%202013.pdf)
- [South Africa health-information regulations](https://www.inforegulator.org.za/wp-content/uploads/2025/10/SECTION-112_2_C_-HEALTH-REGULATIONS-FINAL-1.pdf)
- [Qatar Law No. 13 of 2016](https://www.almeezan.qa/EnglishLaws/132016.pdf)
- [Qatar NCSA: personal data privacy](https://ncsa.gov.qa/en/pages/personal-data-privacy-personal-data-privacy-protection-law)
- [QCB Cloud Computing Regulation](https://www.qcb.gov.qa/Documents/InformationSecurity/Cloud%20Computing%20Regulation.pdf)
