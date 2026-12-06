document.addEventListener("DOMContentLoaded", () => {
  // Mobile menu toggle
  const menuToggle = document.getElementById("menuToggle");
  const navLinks = document.getElementById("navLinks");
  if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
      const open = navLinks.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(open));
    });
    navLinks.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        navLinks.classList.remove("open");
        menuToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Representative Code Tabs
  const codeDisplay = document.getElementById("codeDisplay");
  const codeButtons = document.querySelectorAll("[data-code]");

  const codeSnippets = {
    python: `# Representative Python (pandas) workflow matching project steps
import pandas as pd

# 1. Merge order, product, warehouse, and write-off datasets
merged = (
    orders
    .merge(products, on="product_id", how="left")
    .merge(warehouses, on="warehouse_id", how="left")
)

# 2. Aggregate revenue, shipped units, and write-off attribution
total_revenue = merged["revenue_usd"].sum()        # $95.4M across 205,478 orders
writeoff_summary = (
    write_offs
    .groupby(["loss_reason", "product_category"], as_index=False)["loss_usd"]
    .sum()
    .sort_values("loss_usd", ascending=False)
)

# 3. Seasonal demand & Q1 2026 linear regression forecast + vaccine safety stock
#    Safety stock derived from daily demand variability across 3 vaccine products`,

    sql: `-- Representative SQL validation & filtering pattern
SELECT
    w.warehouse_name,
    p.product_category,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.units_shipped)       AS units_shipped,
    SUM(o.revenue_usd)         AS total_revenue_usd
FROM orders AS o
JOIN products AS p
    ON o.product_id = p.product_id
JOIN warehouses AS w
    ON o.warehouse_id = w.warehouse_id
WHERE o.order_status = 'Fulfilled'
GROUP BY w.warehouse_name, p.product_category
ORDER BY total_revenue_usd DESC;`,

    excel: `/* Representative Excel summary & safety-stock formulas */

1. Loss Share % (Expiry vs. Total Write-Offs):
   =SUMIFS(WriteOffs[Loss_USD], WriteOffs[Reason], "Expiry") / SUM(WriteOffs[Loss_USD])
   -> Returns 80.5% ($758,573 / $942,764)

2. Vaccine Safety Stock (from daily demand history):
   =Z_SCORE * STDEV.S(Daily_Demand_Range) * SQRT(Lead_Time_Days)

3. Experimental Research Summary (UNN Plant Extract Study):
   =AVERAGEIFS(Response_Range, Model_Range, "MgSO4_Diarrhoea", Dose_Range, Group_Dose)`,
  };

  function renderCode(key) {
    if (!codeDisplay || !codeSnippets[key]) return;
    codeDisplay.textContent = codeSnippets[key];
    codeButtons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.code === key);
    });
  }

  codeButtons.forEach((btn) => {
    btn.addEventListener("click", () => renderCode(btn.dataset.code));
  });
  renderCode("python");

  // Copy contact buttons
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const value = btn.dataset.copy;
      if (!value) return;
      try {
        await navigator.clipboard.writeText(value);
        const orig = btn.textContent;
        btn.textContent = "Copied";
        setTimeout(() => {
          btn.textContent = orig;
        }, 1600);
      } catch {
        btn.textContent = value;
      }
    });
  });

  // Contact form -> mailto
  const contactForm = document.getElementById("contactForm");
  const formStatus = document.getElementById("formStatus");
  if (contactForm) {
    contactForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = document.getElementById("senderName").value.trim();
      const email = document.getElementById("senderEmail").value.trim();
      const message = document.getElementById("senderMessage").value.trim();

      const subject = encodeURIComponent(`Portfolio Inquiry from ${name}`);
      const body = encodeURIComponent(`From: ${name} (${email})\n\n${message}`);
      window.location.href = `mailto:brobryann@gmail.com?subject=${subject}&body=${body}`;
      if (formStatus) {
        formStatus.textContent = "Opening your email client to send to brobryann@gmail.com...";
      }
    });
  }

  // Lightbox for project figures
  const lightbox = document.getElementById("lightbox");
  const lightboxImg = document.getElementById("lightboxImg");
  const lightboxTitle = document.getElementById("lightboxTitle");
  const lightboxDesc = document.getElementById("lightboxDesc");
  const lightboxClose = document.getElementById("lightboxClose");

  function closeLightbox() {
    if (!lightbox) return;
    lightbox.classList.remove("open");
    if (lightboxImg) lightboxImg.src = "";
  }

  document.querySelectorAll("[data-lightbox-src]").forEach((trigger) => {
    trigger.addEventListener("click", () => {
      if (!lightbox || !lightboxImg) return;
      lightboxImg.src = trigger.dataset.lightboxSrc || "";
      lightboxImg.alt = trigger.dataset.lightboxTitle || "";
      if (lightboxTitle) lightboxTitle.textContent = trigger.dataset.lightboxTitle || "";
      if (lightboxDesc) lightboxDesc.textContent = trigger.dataset.lightboxDesc || "";
      lightbox.classList.add("open");
    });
  });

  if (lightboxClose) {
    lightboxClose.addEventListener("click", closeLightbox);
  }
  if (lightbox) {
    lightbox.addEventListener("click", (e) => {
      if (e.target === lightbox) closeLightbox();
    });
  }
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeLightbox();
  });
});
