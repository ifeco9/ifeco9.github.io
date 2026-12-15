# Findings summary (for LinkedIn, CV and interviews)

**CV bullet:** Analysed 45,363 encounters and 32,697 prescriptions for 1,038 synthetic patients in SQL (CTEs, window functions, views); found insurers covered 72% of visit costs but 14% of drug costs, and that the costliest 20% of patients drove 61% of spend. Detected and corrected a simulation error that inflated drug costs by $136.7M.

**30-second interview version:** I wanted to know who actually pays for care. Visits were mostly covered, but patients paid 86% of their prescription costs, and four insurers covered under 10%. Spend was concentrated: 52 patients made up a quarter of it. Before any of that, I caught one drug record that would have made drug spend look ten times bigger, and fixed it in a view so every query used the corrected data.
