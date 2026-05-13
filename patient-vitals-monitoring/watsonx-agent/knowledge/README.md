# WatsonX Agent Knowledge Base

This directory contains knowledge documents for the WatsonX Orchestrate agent used in the healthcare vitals monitoring system.

## Documents

### 1. Clinical Thresholds and Alert Classification
**Files**: `clinical-thresholds.md` | `clinical-thresholds.pdf`

Defines clinical thresholds for ICU patient monitoring and alert classification, including:
- Vital sign normal ranges for adults
- Alert severity classification (CRITICAL, HIGH, MEDIUM)
- Age-specific considerations
- Special population guidelines
- Medication considerations
- Trending and pattern analysis

### 2. Medical Intervention Guidelines
**Files**: `intervention-guidelines.md` | `intervention-guidelines.pdf`

Provides evidence-based intervention guidelines for common ICU vitals alerts, including:
- Tachycardia (HR > 120 bpm) management
- Bradycardia (HR < 40 bpm) management
- Hypoxemia (SpO2 < 90%) management
- Hypertensive crisis management
- Hypotension management
- Fever management
- Respiratory distress management

### 3. Care Team Notification Rules
**Files**: `notification-rules.md` | `notification-rules.pdf`

Defines rules for notifying care team members based on alert type, severity, and patient context, including:
- Notification priority levels (STAT, URGENT, ROUTINE)
- Role-based notification matrix
- Alert type-specific notifications
- Multi-alert scenarios
- Time-based notification rules
- Escalation pathways

## File Formats

- **Markdown (.md)**: Source documents in markdown format for easy editing and version control
- **PDF (.pdf)**: Formatted PDF versions for distribution and upload to WatsonX Orchestrate

## Usage

These documents serve as the knowledge base for the WatsonX Orchestrate agent. The agent uses this information to:

1. Assess alert severity based on clinical thresholds
2. Recommend appropriate medical interventions
3. Determine which care team members to notify
4. Provide context-aware clinical decision support

## Updating Documents

To update the knowledge base:

1. Edit the markdown (.md) files
2. Regenerate PDFs using the conversion script:
   ```bash
   python3 md_to_pdf_simple.py
   ```
3. Upload updated PDFs to WatsonX Orchestrate agent configuration

## Conversion Script

The `md_to_pdf_simple.py` script converts markdown files to PDF format using the reportlab library. It handles:
- Headings (H1-H4)
- Paragraphs
- Bullet points and numbered lists
- Code blocks
- Bold and italic text
- Inline code formatting

## Document Versions

- **Version**: 1.0
- **Last Updated**: 2026-04-30
- **Review Frequency**: Quarterly

## References

These documents are based on:
- American Heart Association Guidelines
- Society of Critical Care Medicine (SCCM) Guidelines
- National Early Warning Score (NEWS2)
- Modified Early Warning Score (MEWS)
- ACLS Guidelines
- UpToDate clinical references
- HIPAA and Joint Commission Standards