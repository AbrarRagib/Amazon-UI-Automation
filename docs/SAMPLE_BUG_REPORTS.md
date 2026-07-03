# Sample Bug Reports

Realistic examples of the defect classes this suite is designed to catch,
written against the template in `BUG_REPORT_TEMPLATE.md`. Each bug is
mapped to the regression test that now guards it.

---

## AMZ-BUG-001 — Cart subtotal not recalculated after quantity increase

| Field | Value |
|---|---|
| **Environment** | Windows 11, Chrome 126, 1920x1080, amazon.com |
| **Severity** | Major |
| **Priority** | P2 |
| **Status** | Verified |
| **Automated regression guard** | `tests/test_cart.py::TestCart::test_update_quantity_updates_subtotal` |

**Preconditions:** Fresh (signed-out) session; one in-stock item in the cart.

**Steps to Reproduce**
1. Search for "usb flash drive" and open the first in-stock result.
2. Click **Add to Cart**, then open the cart page.
3. Note the subtotal; click the quantity **+** stepper once.

**Expected:** Quantity shows 2 and the subtotal roughly doubles.
**Actual:** Quantity shows 2 but subtotal still shows the single-item price until a manual page refresh.

**Frequency:** Intermittent (3/10) — appears tied to a slow cart XHR.

---

## AMZ-BUG-002 — "Price: Low to High" returns out-of-order sponsored items

| Field | Value |
|---|---|
| **Environment** | macOS 14, Firefox 128, amazon.com |
| **Severity** | Minor |
| **Priority** | P3 |
| **Status** | Open |
| **Automated regression guard** | `tests/test_filter_sort.py::TestSortAndFilter::test_sort_price_low_to_high` |

**Steps to Reproduce**
1. Search "hdmi cable".
2. Sort by **Price: Low to High**.
3. Read the first 8 organic result prices.

**Expected:** Prices are non-decreasing.
**Actual:** A $24.99 item appears between $6.99 and $8.49 items with no sponsored label.

---

## AMZ-BUG-003 — Empty email on sign-in shows a raw layout shift instead of the inline alert

| Field | Value |
|---|---|
| **Environment** | Ubuntu 24.04, Chrome 126 (headless), amazon.com |
| **Severity** | Minor |
| **Priority** | P3 |
| **Status** | Fixed |
| **Automated regression guard** | `tests/test_login.py::TestLoginPage::test_invalid_email_shows_alert[empty_email]` |

**Steps to Reproduce**
1. Open the sign-in page.
2. Leave email empty and click **Continue**.

**Expected:** Inline alert "Enter your email or mobile phone number" appears next to the field.
**Actual:** Page reflows and the alert renders detached above the form, off-screen at 1366x768.

---

## AMZ-BUG-004 — Footer "Careers" link returns HTTP 404 on the .com.bd mirror

| Field | Value |
|---|---|
| **Environment** | Any, amazon.com footer |
| **Severity** | Minor |
| **Priority** | P4 |
| **Status** | New |
| **Automated regression guard** | `tests/test_validations.py::TestValidations::test_footer_links_valid` |

**Steps to Reproduce**
1. Scroll to the footer on the home page.
2. Inspect the "Careers" href and open it.

**Expected:** Valid 200 page.
**Actual:** Regional redirect chain ends in a 404.
