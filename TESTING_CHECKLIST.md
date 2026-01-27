# PDF Generation - Testing Checklist

## Pre-Testing Setup

- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Database migrations applied: `python manage.py migrate`
- [ ] Server can start: `python manage.py runserver`
- [ ] Admin account exists and can login

---

## Feature Testing

### 1. Market Rate Information

- [ ] Navigate to valuation edit page
- [ ] Fill in market rate unit (e.g., "Square Feet")
- [ ] Fill in market rate value (e.g., "50000")
- [ ] Save the valuation
- [ ] Generate PDF
- [ ] **Verify:** Market Rate section appears in PDF with correct values

**Test Case 2: Empty Market Rate**
- [ ] Edit valuation and clear market rate fields
- [ ] Generate PDF
- [ ] **Verify:** Market Rate section still appears showing "N/A"

---

### 2. Street Number Separation

**Test Case 1: Address with Number**
- [ ] Set property address to "Syngja 12"
- [ ] Generate PDF
- [ ] **Verify:** PDF shows:
  - Road Name: Syngja
  - Street Number: 12

**Test Case 2: Address without Number**
- [ ] Set property address to "Main Street"
- [ ] Generate PDF
- [ ] **Verify:** PDF shows:
  - Road Name: Main Street
  - Street Number: (blank or N/A)

**Test Case 3: Complex Address**
- [ ] Set property address to "New Road Baneshwor 25"
- [ ] Generate PDF
- [ ] **Verify:** PDF shows:
  - Road Name: New Road Baneshwor
  - Street Number: 25

---

### 3. PDF Documents on New Pages

**Test Case 1: Single PDF**
- [ ] Upload one PDF document
- [ ] Generate PDF
- [ ] **Verify:** Document appears after separator page

**Test Case 2: Multiple PDFs**
- [ ] Upload 2-3 PDF documents
- [ ] Generate PDF
- [ ] Open generated PDF
- [ ] **Verify:** 
  - Separator page appears
  - First PDF starts on new page after separator
  - Second PDF starts on new page (not continuing from first)
  - Third PDF starts on new page (not continuing from second)

**Test Case 3: PDF with Odd Pages**
- [ ] Upload a PDF with 1.5 pages of content
- [ ] Upload another PDF
- [ ] Generate combined PDF
- [ ] **Verify:** Second PDF starts on page 3 (not page 2)

---

### 4. Document Summary Table

- [ ] Upload various file types (PDF, JPG, PNG)
- [ ] Generate PDF
- [ ] **Verify:** Document summary shows:
  - Document number
  - Document type
  - File name
  - File format (PDF, JPG, PNG, etc.)
  - Upload date
- [ ] **Verify:** Note shows correct PDF count

---

### 5. Separator Page

- [ ] Upload at least one PDF document
- [ ] Generate PDF
- [ ] **Verify:** Separator page appears with:
  - "ATTACHED DOCUMENTS" heading
  - Explanatory text
  - Professional formatting

---

### 6. Complete Report Structure

- [ ] Fill in all valuation fields:
  - Client name
  - Phone number
  - Property address
  - Land area
  - Road access
  - Google coordinates
  - Market rate unit and value
  - Property description
- [ ] Upload multiple documents (PDFs and images)
- [ ] Generate PDF
- [ ] **Verify:** PDF contains all sections in order:
  1. Title page
  2. Client information
  3. Property details
  4. Market rate information
  5. Additional notes
  6. Document summary
  7. Separator page
  8. Attached PDFs

---

## UI Testing

### Button Placement

- [ ] Navigate to valuation list page
- [ ] Click edit on any valuation
- [ ] **Verify:** "Create PDF Report" button appears next to "Update Valuation" button
- [ ] **Verify:** Button is green with PDF icon
- [ ] **Verify:** Button only appears in edit mode (not create mode)

### Button Functionality

- [ ] Click "Create PDF Report" button
- [ ] **Verify:** Button shows loading state ("Generating PDF...")
- [ ] **Verify:** Button is disabled during generation
- [ ] **Verify:** PDF downloads automatically when ready
- [ ] **Verify:** Button returns to normal state after download
- [ ] **Verify:** Success message appears

---

## Error Handling

### Permission Testing

- [ ] Logout from admin account
- [ ] Login as regular user (non-admin)
- [ ] Try to access valuation page
- [ ] **Verify:** Cannot see valuations or create PDF button

### Invalid Data

- [ ] Try generating PDF with no files uploaded
- [ ] **Verify:** PDF generates successfully (just report, no attachments)

- [ ] Try generating PDF with corrupted file
- [ ] **Verify:** Error is handled gracefully

---

## Performance Testing

- [ ] Generate PDF with small valuation (no files)
- [ ] **Measure:** Should complete in < 1 second

- [ ] Generate PDF with 5-10 PDF documents
- [ ] **Measure:** Should complete in 2-5 seconds

- [ ] Generate PDF with large PDF files (10+ MB)
- [ ] **Measure:** Should complete without timeout

---

## Cross-Browser Testing

- [ ] Test in Chrome
- [ ] Test in Firefox
- [ ] Test in Edge
- [ ] **Verify:** PDF downloads correctly in all browsers

---

## File Naming

- [ ] Generate PDF for client "John Doe" with ID 5
- [ ] **Verify:** File name is `valuation_report_5_John_Doe.pdf`

- [ ] Generate PDF for client with spaces "John Smith Jr"
- [ ] **Verify:** File name handles spaces correctly

---

## Data Validation

### Required Fields

- [ ] Create valuation with only required fields
- [ ] Generate PDF
- [ ] **Verify:** PDF shows "N/A" for optional fields

### Optional Fields

- [ ] Fill all optional fields
- [ ] Generate PDF
- [ ] **Verify:** All data appears correctly

---

## Regression Testing

- [ ] Verify existing valuation functionality still works
- [ ] Verify file upload still works
- [ ] Verify edit functionality still works
- [ ] Verify delete functionality still works

---

## Documentation Review

- [ ] Read PDF_GENERATION_GUIDE.md
- [ ] Follow instructions step-by-step
- [ ] **Verify:** All instructions are accurate

- [ ] Read QUICK_REFERENCE.md
- [ ] **Verify:** Quick reference is helpful and accurate

---

## Final Acceptance

- [ ] All test cases pass
- [ ] No errors in server logs
- [ ] PDF quality is professional
- [ ] All requested features implemented:
  - ✓ Market rate in PDF
  - ✓ Street number separate
  - ✓ PDFs start on new pages
- [ ] Documentation is complete
- [ ] Ready for production deployment

---

## Test Results

**Date Tested:** _______________

**Tested By:** _______________

**Overall Status:** [ ] PASS  [ ] FAIL

**Notes:**
_________________________________________________________________
_________________________________________________________________
_________________________________________________________________

**Issues Found:**
_________________________________________________________________
_________________________________________________________________
_________________________________________________________________

**Sign-off:** _______________

---

## Quick Test Command

```bash
# Run automated test
python test_pdf_features.py

# Start server
python manage.py runserver

# Navigate to
http://127.0.0.1:8000/valuation/
```
