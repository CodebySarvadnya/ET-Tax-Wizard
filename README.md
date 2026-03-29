# 🧾 ET Tax Wizard — AI Money Mentor

An AI-powered personal tax advisor that lives inside ET. Upload your Form 16 or enter your salary details — the wizard identifies every deduction you're missing, compares Old vs New tax regime with your exact numbers, and gives you a personalised investment plan. All powered by a **local AI** — your data never leaves your machine.

---

## ✨ Features

### 📋 Smart Data Entry
- Clean two-column card layout for salary and deduction inputs
- **Form 16 PDF Auto-extraction** — upload your Form 16 and Ollama reads it and fills the form automatically
- All inputs grouped by category: Income · HRA & Rent · Chapter VI-A Deductions · Your Profile

### 📊 Tax Analysis Dashboard
- Side-by-side Old Regime vs New Regime tax comparison
- **Income Waterfall Chart** — visualises exactly how Gross Salary → Taxable Income
- **Deduction Utilisation Bars** — shows how much of each annual limit (80C, 80D, NPS, etc.) you've claimed
- Missed deductions panel with exact rupee amounts you're leaving on the table
- Section 87A rebate, surcharge, and 4% cess all correctly applied

### 🔬 What-If Tax Simulator
- Four interactive sliders: 80C · 80D · NPS · Home Loan Interest
- **Real-time tax recalculation** as you drag — no page reload
- Before vs After bar chart comparing current and optimised scenarios
- Shows monthly saving equivalent (annual saving ÷ 12)

### 📐 Regime Switch Threshold
- **Binary-search algorithm** finds the exact deduction amount where Old Regime becomes better than New Regime
- Line chart plots Old and New regime taxes across a deduction range (₹0–₹3.5L)
- Your position and the breakeven point both marked on the chart
- Clear verdict: how much more you need to invest (if any) to make Old Regime worthwhile

### 🤖 AI CA Mentor (Powered by Ollama)
- Uses your local LLM — no API key, no internet, no cost
- Auto-selects the best available model (`mistral` → `llama3:8b` → `llama3.2:3b`)
- Structured 4-section output: Regime Recommendation · Tax Walkthrough · Missed Deductions · Investment Action Plan
- Personalised to your risk profile (Low / Medium / High) and monthly surplus
- Temperature set to 0.3 for consistent, factual responses

### 📄 PDF Report Export
- Professional one-page PDF with ET branding
- Includes: regime comparison table, deduction breakdown, missed deductions, what-if scenario
- If AI report was generated, it's appended as a second page
- Download in one click — share with your CA or keep for records

---

## 🏗️ Project Structure

```
et-tax-wizard/
│
├── app.py                        # Main Streamlit application
│
├── engine/                       # Pure Python tax calculation engine
│   ├── slabs.py                  # Tax slabs + Section 87A rebate + cess
│   ├── hra.py                    # HRA exemption calculator
│   ├── deductions.py             # 80C, 80D, NPS, 24(b), 80TTA/TTB, surcharge
│   ├── old_regime.py             # Complete Old Regime tax computation
│   ├── new_regime.py             # Complete New Regime tax computation
│   └── compare.py                # Orchestrator: compare + what-if + threshold
│
├── llm_ollama/                   # Local AI integration
│   ├── explain2.py               # Ollama CA explanation generator
│   └── pdf_parser.py             # Form 16 PDF extractor via Ollama
│
├── prompt.txt                    # CA rules prompt for the LLM
└── README.md
```

---

## ⚙️ Tax Engine — What's Covered

### Old Regime
| Component | Details |
|---|---|
| HRA Exemption | Min of: Actual HRA · 50%/40% of Basic · Rent − 10% Basic |
| Standard Deduction | ₹50,000 |
| Professional Tax | Capped at ₹2,500/year |
| **80C** | EPF + PPF + ELSS + LIC — max ₹1,50,000 |
| **80D** | Self (₹25k/₹50k) + Parents (₹25k/₹50k) based on age |
| **NPS 80CCD(1B)** | Voluntary employee NPS — extra ₹50,000 |
| **NPS 80CCD(2)** | Employer NPS — 10% of Basic (private employees) |
| **Section 24(b)** | Home loan interest — max ₹2,00,000 |
| **80TTA / 80TTB** | Savings interest — ₹10k (<60 yrs) · ₹50k (60+) |
| Section 87A Rebate | Full rebate if taxable income ≤ ₹5,00,000 |
| Surcharge | 10%–37% on incomes above ₹50 lakh |
| Cess | 4% on (tax + surcharge) |

### New Regime
| Component | Details |
|---|---|
| Standard Deduction | ₹50,000 (introduced FY 2023-24) |
| NPS 80CCD(2) | Employer NPS — 10% of Basic (available in new regime) |
| Section 87A Rebate | Full rebate if taxable income ≤ **₹7,00,000** |
| Surcharge | Capped at 25% max (vs 37% in old regime) |
| Cess | 4% on (tax + surcharge) |
| All other deductions | ❌ Not available |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai) installed and running

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/et-tax-wizard.git
cd et-tax-wizard
```

### 2. Install Python dependencies

```bash
pip install streamlit pandas plotly fpdf2 pdfplumber requests
```

Or with a requirements file:

```bash
pip install -r requirements.txt
```

### 3. Install and start Ollama

```bash
# Install Ollama from https://ollama.ai
# Then pull a model (choose one based on your RAM):

ollama pull llama3.2:3b    # Recommended: fast, ~2 GB RAM
ollama pull mistral         # Better quality, ~5 GB RAM
ollama pull llama3:8b       # Best quality, ~8 GB RAM

# Start the Ollama server
ollama serve
```

### 4. Run the app

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## 📦 Requirements

```
streamlit>=1.32.0
pandas>=2.0.0
plotly>=5.18.0
fpdf2>=2.7.0
pdfplumber>=0.10.0
requests>=2.31.0
```

**`requirements.txt`** — create this file in your project root:

```
streamlit
pandas
plotly
fpdf2
pdfplumber
requests
```

---

## 🧠 How the AI Works

The project uses **Ollama** — a local LLM runtime — meaning everything runs on your machine with zero API costs and zero data privacy concerns.

### Form 16 Extraction (`pdf_parser.py`)
1. `pdfplumber` extracts raw text from the uploaded PDF
2. Text is truncated to 3,000 characters to fit within the model's context window
3. Ollama (`llama3.2:3b`) receives a structured extraction prompt with field mapping hints
4. Response is validated and cleaned before use (all fields must be non-negative integers)
5. If extraction fails, realistic demo data is used as a fallback

### CA Report Generation (`explain2.py`)
1. The full tax JSON (both regimes, missed deductions, what-if, threshold) is serialised
2. Combined with `prompt.txt` rules and the user's risk profile + monthly surplus
3. Sent to the best available local Ollama model
4. `temperature: 0.3` ensures factual, consistent responses (not creative/hallucinated)
5. Output is structured into 4 sections: Recommendation · Walkthrough · Missed Deductions · Investment Plan

### Model Selection Logic
The app automatically picks the best model you have installed:
```
mistral → llama3:8b → llama3.2:3b → llama2
```

---

## 🔒 Privacy & Security

| Concern | Answer |
|---|---|
| Is my salary data sent to any server? | ❌ Never. All calculations run in Python locally. |
| Does the AI send data to the cloud? | ❌ Never. Ollama runs fully offline on your machine. |
| Is any data stored between sessions? | ❌ Streamlit session state is cleared on refresh. |
| Does it need an internet connection? | Only to load Google Fonts (cosmetic). Fully functional offline. |

---

## 📐 Architecture

```
User Input (Streamlit UI)
        │
        ▼
  build_user_data()          ← Collects all form values from session state
        │
        ▼
compare_tax_regimes(data)    ← engine/compare.py
   ├── calculate_old_regime_tax()   ← HRA + all Chapter VI-A deductions
   ├── calculate_new_regime_tax()   ← Std deduction + employer NPS only
   ├── detect_missed_deductions()   ← Flags unclaimed limits with savings
   ├── _simulate_optimised_old_regime()   ← What-If: max all deductions
   └── _find_regime_switch_threshold()    ← Binary search crossover point
        │
        ▼
   tax_result dict            ← Stored in st.session_state
        │
        ├──▶ Analysis Page    (charts + deduction bars + missed deductions)
        ├──▶ What-If Page     (live slider recalculation)
        ├──▶ Threshold Page   (crossover line chart)
        ├──▶ AI CA Page       → generate_explanation() → Ollama → report
        └──▶ PDF Page         → FPDF → downloadable report
```

---

## 💡 Key Design Decisions

**Why Ollama instead of a cloud LLM?**
The problem statement targets 95% of Indians — many of whom are rightfully cautious about sharing financial data. A local LLM removes the single biggest adoption barrier: trust. Zero cost, zero data leakage, works offline.

**Why a binary-search for the regime threshold?**
The tax function is not algebraically invertible (slabs + rebate + cess make it non-linear), so we find the crossover point numerically with 40 iterations — achieving sub-₹1 precision in milliseconds.

**Why Cormorant Garamond + Outfit fonts?**
ET's brand is editorial and authoritative. Cormorant Garamond (used in financial journalism and luxury publishing) gives metric values and headings gravitas. Outfit provides clean legibility for data-dense UI.

**Why session-state driven navigation instead of Streamlit tabs?**
Tabs force all tab content to render on every rerun. The sidebar navigation pattern only renders the active page, keeping the What-If Simulator snappy even as it recalculates on every slider drag.

---

## 🗺️ Roadmap / Future Scope

- [ ] **Capital Gains Tax module** — STCG / LTCG from equity and mutual funds
- [ ] **Multiple Form 16 support** — for job changers with two employers in one FY
- [ ] **SIP Investment Tracker** — month-by-month plan with expected returns
- [ ] **Freelancer / ITR-4 mode** — presumptive taxation under Section 44ADA
- [ ] **WhatsApp Bot integration** — send salary slip, get regime recommendation via chat
- [ ] **Multi-year comparison** — FY 2023-24 vs FY 2024-25 side by side
- [ ] **Dark mode** — full CSS variable system already in place, one toggle away

---

## 👨‍💻 Built With

| Library | Purpose |
|---|---|
| [Streamlit](https://streamlit.io) | Web app framework |
| [Plotly](https://plotly.com/python/) | Interactive charts (bar, waterfall, line) |
| [Pandas](https://pandas.pydata.org) | Data handling for chart DataFrames |
| [fpdf2](https://pyfpdf.github.io/fpdf2/) | PDF report generation |
| [pdfplumber](https://github.com/jsvine/pdfplumber) | Form 16 PDF text extraction |
| [Ollama](https://ollama.ai) | Local LLM runtime (no API key needed) |
| [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) | Display typography |
| [Outfit](https://fonts.google.com/specimen/Outfit) | UI body typography |

---

## 🏆 Hackathon Context

**Problem Statement:** 95% of Indians don't have a financial plan. Financial advisors charge ₹25,000+ per year and serve only HNIs. Build an AI-powered personal finance mentor that turns confused savers into confident investors.

**Our Answer — Tax Wizard:**
- Upload Form 16 → AI extracts your salary structure
- Engine models Old vs New regime with your exact numbers and identifies every deduction you're missing
- Suggests tax-saving investments ranked by your risk profile and liquidity needs
- Generates a PDF report you can take to your CA
- 100% local AI — no subscription, no privacy risk, no internet dependency

---

## 📄 Disclaimer

This tool is built for the ET Hackathon and provides **AI-generated tax estimates** based on publicly available FY 2024-25 tax rules. It is **not registered financial or investment advice**. Always consult a SEBI-registered financial advisor or a qualified CA before making tax or investment decisions.

Tax rules used: Income Tax Act 1961 · Finance Act 2023 · FY 2024-25 slabs · Section 87A rebate · SSS · Section 80C/80D/80CCD/24(b)/80TTA/80TTB.

---

