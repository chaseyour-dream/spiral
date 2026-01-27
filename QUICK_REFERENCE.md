# PDF Generation - Quick Reference Card

## 🎯 Key Features

| Feature | Description | Status |
|---------|-------------|--------|
| **Market Rate Display** | Always shown in PDF (even if N/A) | ✅ |
| **Separate Address Fields** | Road Name and Street Number split | ✅ |
| **New Page for PDFs** | Each PDF starts on fresh page | ✅ |
| **Separator Page** | Clear division before attachments | ✅ |
| **Document Summary** | Enhanced table with format info | ✅ |

---

## 📍 Button Location

```
Edit Valuation Form
└── Bottom of form
    ├── [Update Valuation File] (Blue button)
    └── [Create PDF Report] (Green button) ← HERE
```

---

## 📄 PDF Structure

```
Page 1-2: Main Report
├── Title & Company Info
├── Client Information
│   ├── Client Name
│   ├── Phone Number
│   ├── Road Name ← SEPARATE
│   └── Street Number ← SEPARATE
├── Property Details
├── Market Rate Information ← ALWAYS SHOWN
├── Additional Notes
└── Document Summary

Page 3: Separator
└── "ATTACHED DOCUMENTS" heading

Page 4+: Attached PDFs
├── Document 1 (new page) ← STARTS HERE
├── Document 2 (new page) ← STARTS HERE
└── Document 3 (new page) ← STARTS HERE
```

---

## 🔧 Quick Test

```bash
# 1. Test database
python test_pdf_features.py

# 2. Start server
python manage.py runserver

# 3. Navigate to
http://127.0.0.1:8000/valuation/

# 4. Edit valuation → Click "Create PDF Report"
```

---

## 📊 Market Rate Units

| Code | Display Name |
|------|--------------|
| `sqft` | Square Feet |
| `sqm` | Square Meter |
| `ropani` | रोपनी (Ropani) |
| `ana` | आना (Ana) |
| `haat` | हाट (Haat) |
| `bigha` | बिघा (Bigha) |
| `katha` | कठा (Katha) |
| `dhur` | धुर (Dhur) |

---

## 🔐 Access Requirements

- ✅ Must be logged in
- ✅ Must be admin or staff user
- ✅ CSRF token required (automatic)

---

## 📦 Dependencies

```
reportlab==4.0.7  → PDF generation
PyPDF2==3.0.1     → PDF merging
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Button not visible | Only shows when editing existing valuation |
| PDF generation fails | Check admin/staff permissions |
| Missing market rate | Will show "N/A" - this is normal |
| PDFs not merged | Verify files are valid PDFs |

---

## 📞 Endpoint

```
POST /valuation/valuations/<id>/generate-pdf/
```

**Response:** PDF file download

---

## ✨ What's New

1. **Market Rate** - Always displayed (was conditional)
2. **Address Split** - Road name + street number separate
3. **Page Breaks** - Each PDF on new page (was continuous)
4. **Separator** - Clear division page added
5. **Format Column** - Shows file type in summary

---

## 📝 Example Output

**Input:**
- Client: Darpan
- Phone: 9856030801
- Address: Syngja 12
- Market Rate: Not set
- Files: 2 PDFs

**PDF Output:**
```
Page 1: Report with:
  - Client Name: Darpan
  - Phone: 9856030801
  - Road Name: Syngja
  - Street Number: 12
  - Market Rate Per Unit: N/A
  - Market Rate Value: N/A

Page 2: Document Summary
  - 2 PDF documents listed

Page 3: Separator
  - "ATTACHED DOCUMENTS"

Page 4-X: Admit.pdf (full document)
Page X+1-Y: B & D T1 2081.pdf (full document)
```

---

## 🎨 File Naming

```
valuation_report_{id}_{client_name}.pdf

Example:
valuation_report_11_Darpan.pdf
```

---

## ⚡ Performance

- Small reports: < 1 second
- With PDFs: 2-5 seconds (depends on file size)
- Large PDFs: May take longer (normal)

---

## 📚 Documentation

- **Full Guide:** `PDF_GENERATION_GUIDE.md`
- **Implementation:** `IMPLEMENTATION_SUMMARY.md`
- **Updates:** `UPDATED_FEATURES.md`
- **This Card:** `QUICK_REFERENCE.md`
