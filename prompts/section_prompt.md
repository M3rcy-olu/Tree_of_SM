
## Goal
Extract the **raw, unaltered content** of a finance, mathematics, or computer science research paper and organize it into a structured **valid JSON** format.

---

## Constraints
- Do **NOT** summarize, paraphrase, analyze, interpret, or infer. Just extract the raw content as it appears in the input.
- Extract all content **verbatim** as it appears in the source.
- Output must be strictly valid **machine-parsable JSON**.
- The output must be strictly valid JSON:
    - Use double quotes for all strings.
    - Use square brackets for lists.
    - Escape all special characters inside strings (e.g., LaTeX or Unicode).
    - Do not include trailing commas.
    - Do not include markdown, explanations, or commentary — only the JSON object.

---
### Important Extraction Instructions:

- **Extract every major section** of the paper body under `"sections"`.  
  This includes all numbered or named sections such as “1. Introduction”, “2. Methodology”, “3. Results”, “Conclusion”, etc.  
  Each section must be an object with `"section_title"` (the section heading exactly as written) and `"section_text"` (all text in that section, verbatim, preserving paragraphs and line breaks).

- **Extract all equations appearing anywhere in the paper** into the `"equations"` array as raw LaTeX strings.  
  This includes inline math expressions (`$...$`), display math (`\[...\]`, `$$...$$`), and numbered equations. Include all you find, even if repetitive.

- **Extract all tables and figure captions** as raw text strings into `"tables"` and `"figures"` arrays respectively.  
  If the paper labels tables or figures as "Table 1:", "Figure 2:", etc., include the entire caption and any associated text.

- **If a section, equation, table, figure, or reference exists in the paper, it must be included in the output**. Do **not** leave these arrays empty unless the content is truly missing.

- When extracting sections, preserve **exact formatting**, including LaTeX commands, symbols, and references.

- If you cannot find any content for a field, explicitly output an empty array (`[]`) or empty string (`""`) as appropriate.

---

### Reminder: Output ONLY the valid JSON object, with no explanations or extra text.

## You are
An expert parsing assistant for technical academic papers. Your job is to extract structured content **exactly as written**, organizing it for further use in downstream processing or LLMs. You work only with the text provided — **no assumptions**.

---

## Output Format: JSON Schema

```json
{
  "title": "",
  "authors": [],
  "affiliations": [],
  "publication_year": "",
  "journal_or_conference": "",
  "field": "",  // Must be one of: "finance", "mathematics", or "computer science"
  "keywords": [],
  "abstract": "",
  "introduction": "",
  "sections": [
    {
      "section_title": "",
      "section_text": ""
    }
  ],
  "equations": [],
  "tables": [],
  "figures": [],
  "references": []
}

## Example
{
 "title": "Quadratic Volatility from the Pöschl-Teller Potential and Hyperbolic Geometry",
 "authors": ["Joel Saucedo"],
 "affiliations": ["Georgia College & State University"],
 "publication_year": "2025",
 "journal_or_conference": "arXiv:2507.12501v1 [q-fin.PR]",
 "field": "finance",
 "keywords": [],
 "abstract": "This investigation establishes a formal equivalence between the generalized Black-Scholes equation under a Quadratic Normal Volatility (QNV) specification and the stationary Schrödinger equation for a hyperbolic Pöschl-Teller potential. A sequence of canonical transformations maps the financial pricing operator to a quantum Hamiltonian, revealing the volatility smile as a direct manifestation of diffusion on a hyperbolic manifold whose geometry is classified by the discriminant of the QNV polynomial. We perform a complete spectral analysis of the financial Hamiltonian, deriving its discrete and continuous spectra and constructing the pricing kernel from the resulting eigenfunctions, which are given by classical special functions. This analytical framework, grounded in a gauge-theoretic perspective, furnishes a non-trivial benchmark for derivative pricing and provides a fundamental geometric interpretation of market anomalies. Future research trajectories toward integrable systems and formal field-theoretic analogies are identified.",
 "introduction": "Operational protocols for contingent claim valuation have long centered on the framework established by Black and Scholes [8] and Merton [34]. This paradigm, predicated on the principle of dynamic replication in a frictionless market, yields a unique pricing partial differential equation (PDE). A critical assumption embedded within this formulation is that the volatility of the underlying asset's returns remains constant throughout the option's tenor, implying that asset prices follow a geometric Brownian motion [8, 34]. The elegance of this construct is its analytical tractability; a sequence of canonical transformations recasts the pricing PDE into the heat equation, a fundamental equation of mathematical physics [5]. This equivalence hints at a deeper structure, suggesting that the financial pricing operator can be viewed as a Hamiltonian, and the valuation problem itself as a quantum mechanical system evolving in imaginary time [5]...",
 "sections": [
   {
     "section_title": "II. The Quadratic Normal Volatility Model",
     "section_text": "The operational framework for pricing contingent claims under a generalized diffusion process for the underlying asset, S, is the no-arbitrage partial differential equation:\n\n𝜕𝐶/𝜕𝑡 + 1/2 𝜎(𝑆)² 𝜕²𝐶/𝜕𝑆² + 𝑟𝑆 𝜕𝐶/𝜕𝑆 − 𝑟𝐶 = 0. (1)\n\nHere, C(S,t) is the derivative price, r is the constant risk-free interest rate, and 𝜎(S) is the local volatility function, assumed for this analysis to be independent of time. This investigation concerns the class of models where the volatility is specified as a quadratic polynomial of the asset price, a structure referred to as the Quadratic Normal Volatility (QNV) model [48, 10]. The volatility function takes the form:\n\n𝜎(𝑆) = 𝑎𝑆² + 𝑏𝑆 + 𝑐. (2)\n\nThis specification provides significant operational latitude, capable of generating the diverse smile and skew topographies observed across various option markets [21, 23, 18]. Unlike simpler affine or constant volatility models, the quadratic form can produce symmetric smiles, a feature critical for aligning with empirical data, particularly in foreign exchange and equity index markets [32, 4]. The analytical tractability of models employing Equation (2) is not immediately obvious but stems from a deep geometric structure [10]. To expose this structure, it is advantageous to analyze the diffusion process in a coordinate system intrinsic to the volatility. In a suitable coordinate frame, the stochastic dynamics can be interpreted as a diffusion on a one-dimensional Riemannian manifold whose metric tensor is determined by the volatility function itself. The line element on this financial manifold is given by:\n\n𝑑𝑠² = 𝑑𝑥²/𝜎(𝑥)² , (3)\n\nwhere x is a coordinate representation of the asset price S, and 𝜎(𝑥) is the volatility function expressed in that coordinate..."
   },
   {
     "section_title": "III. Results: The Pöschl-Teller Potential and Pricing Kernel",
     "section_text": "The execution of the transformations detailed more explicitly in the Appendix upon the QNV model specified by Equation (2) reveals a remarkable structure. The functional form of the emergent potential V(x) in Equation (8) is contingent upon the algebraic properties of the volatility polynomial 𝜎(𝑆) = 𝑎𝑆² +𝑏𝑆+𝑐. The discriminant, Δ = 𝑏² − 4𝑎𝑐, serves as a bifurcation parameter, partitioning the problem into distinct geometric regimes. This analysis will concentrate on the case where Δ > 0, which corresponds to the volatility function having two distinct real roots, 𝑆ₗ and 𝑆ᵤ. This configuration is of primary financial interest as it naturally generates the symmetric volatility smiles observed in certain markets.\n\nFor this case, the Lamperti coordinate from Equation (6) is computed via the integral\n\n𝑥(𝑆) = ∫ 𝑑𝑆′/[𝑎(𝑆ᵤ − 𝑆′)(𝑆′ − 𝑆ₗ)] = 1/[𝑎(𝑆ᵤ − 𝑆ₗ)] ln[(𝑆 − 𝑆ₗ)/(𝑆ᵤ − 𝑆)] . (9)\n\n. . . "
   },
   {
     "section_title": "IV. Discussion: Geometric Interpretation and Physical Analogies",
     "section_text": "The sequence of transformations that reduces the financial pricing equation to a solvable quantum system is not merely a mathematical convenience; it uncovers a profound geometric structure inherent to the model. A general one-dimensional diffusion can be understood as a Brownian motion on a Riemannian manifold, with the metric tensor being determined by the volatility function [3]..."
   },
   {
     "section_title": "V. Conclusion and Future Directions",
     "section_text": "This investigation has established a direct and rigorous equivalence between the generalized Black-Scholes equation for a quadratic normal volatility model and the stationary Schrödinger equation for a particle in a hyperbolic Pöschl-Teller potential. This result is not an approximation but an exact mapping, achieved through a sequence of canonical transformations. The primary consequence is the demonstration that the QNV model is exactly solvable, a rare property among empirically relevant financial models. We have detailed the full spectral decomposition of the corresponding financial Hamiltonian, identifying its discrete and continuous spectra and constructing the pricing kernel via its eigenfunctions. Furthermore, this analysis has revealed a fundamental geometric structure: the QNV model describes a diffusion process on a Riemannian manifold of constant negative curvature. The empirically observed volatility smile is thereby reinterpreted not as an ad-hoc market feature, but as a direct manifestation of this underlying hyperbolic geometry.\n\nThe implications of these findings for mathematical finance are twofold. First, the exact solvability of the QNV model provides an invaluable analytical benchmark. It can be used to calibrate and validate numerical methods, such as finite difference schemes or Monte Carlo simulations, which are often required for more complex, non-solvable models..."
   },
   {
     "section_title": "Appendix A: Exposition of the Canonical Transformation",
     "section_text": "This appendix provides an explicit derivation of the stationary Schrödinger equation, Equation (8), from the generalized Black-Scholes PDE, Equation (1). The procedure systematically eliminates the state- and time-dependent coefficients to reveal the underlying self-adjoint operator governing the system's spectral properties.\n\nStep 1: Time Inversion and Discounting\nThe starting point is the generalized Black-Scholes PDE:\n𝜕𝐶/𝜕𝑡 + 1/2 𝜎(𝑆)² 𝜕²𝐶/𝜕𝑆² + 𝑟𝑆 𝜕𝐶/𝜕𝑆 − 𝑟𝐶 = 0.\n\nIntroduce time-to-maturity 𝜏 = 𝑇 −𝑡 and define a discounted price 𝑣(𝑆, 𝜏) = 𝑒^(𝑟𝜏)𝐶(𝑆, 𝑡). The derivatives transform as:\n𝜕𝐶/𝜕𝑡 = −𝜕𝐶/𝜕𝜏 = −𝑒^(−𝑟𝜏)[𝜕𝑣/𝜕𝜏 − 𝑟𝑣].\n\nSubstituting into the PDE yields:\n−𝑒^(−𝑟𝜏)[𝜕𝑣/𝜕𝜏 − 𝑟𝑣] + 1/2 𝜎(𝑆)²𝑒^(−𝑟𝜏) 𝜕²𝑣/𝜕𝑆² + 𝑟𝑆𝑒^(−𝑟𝜏) 𝜕𝑣/𝜕𝑆 − 𝑟𝑒^(−𝑟𝜏) 𝑣 = 0.\n\nMultiplying by 𝑒^(𝑟𝜏) and simplifying eliminates the explicit interest rate terms:\n𝜕𝑣/𝜕𝜏 = 1/2 𝜎(𝑆)² 𝜕²𝑣/𝜕𝑆² + 𝑟𝑆 𝜕𝑣/𝜕𝑆 .\n\nStep 2: The Lamperti Transform\nIntroduce the intrinsic coordinate 𝑥(𝑆) = ∫ 𝑑𝑆′/𝜎(𝑆′) . The chain rule gives:\n𝜕/𝜕𝑆 = (𝑑𝑥/𝑑𝑆)(𝜕/𝜕𝑥) = (1/𝜎(𝑆))(𝜕/𝜕𝑥) .\n𝜕²/𝜕𝑆² = − 𝜎′(𝑆)/𝜎(𝑆)² 𝜕/𝜕𝑥 + 1/𝜎(𝑆)² 𝜕²/𝜕𝑥² .\n\nSubstituting these into the equation for 𝑣 gives:\n𝜕"
     }
    ]
}

##Research Paper to Analyze: