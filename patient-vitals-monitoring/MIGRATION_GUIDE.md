# Migration Guide: Patient Vitals Monitoring System

This document explains the separation of the ICU Patient Vitals Monitoring System into an independent, standalone repository.

## 📋 Overview

The patient vitals monitoring system has been extracted from the original `confluent-kafka` repository into a self-contained `patient-vitals-monitoring` directory. This separation ensures clean organization and allows the healthcare system to be developed, deployed, and maintained independently from other applications (such as fraud detection).

## 🔄 What Changed

### Before (Original Structure)
```
confluent-kafka/
├── confluent-healthcare/          # Healthcare implementation
├── confluent-setup/               # Fraud detection setup
├── consumer-app/                  # Fraud detection consumers
└── labs/                          # Mixed labs (healthcare + fraud)
    ├── part1-confluent-cep/
    └── part2-watsonx-orchestrate/
        └── fraud-alert-demo-knowledge/  # Fraud-specific
```

### After (New Structure)
```
confluent-kafka/
├── patient-vitals-monitoring/     # ✅ NEW: Independent healthcare system
│   ├── README.md                  # Comprehensive project documentation
│   ├── Healthcare_README.md       # Detailed healthcare overview
│   ├── Healthcare_DEPLOYMENT_GUIDE.md
│   ├── .gitignore                 # Healthcare-specific ignores
│   ├── config/                    # Environment configuration
│   ├── consumers/                 # Alert consumers
│   ├── producers/                 # Vitals producers
│   ├── schemas/                   # Healthcare schemas
│   ├── sql/                       # Flink and Iceberg SQL
│   ├── watsonx-agent/            # Agent configuration
│   ├── labs/                      # Healthcare-only labs
│   │   ├── README.md
│   │   ├── LAB_STRUCTURE.md
│   │   ├── lab1-confluent-setup/
│   │   └── lab2-testing-vitals-scenarios/
│   ├── tests/
│   └── docs/
├── confluent-healthcare/          # Original (can be removed after verification)
├── confluent-setup/               # Fraud detection (unchanged)
├── consumer-app/                  # Fraud detection (unchanged)
└── labs/                          # Original labs (unchanged)
```

## 📦 What Was Moved

### Complete Copy
All content from `confluent-healthcare/` was copied to `patient-vitals-monitoring/`:
- ✅ All Python producers and consumers
- ✅ All JSON schemas
- ✅ All SQL queries (Flink and Iceberg)
- ✅ All watsonx agent configuration
- ✅ All documentation files
- ✅ Configuration templates

### Labs Integration
Healthcare-specific labs were integrated:
- ✅ `confluent-healthcare/Labs/` → `patient-vitals-monitoring/labs/`
- ✅ Lab 1: Confluent Cloud Setup
- ✅ Lab 2: Testing Vitals Scenarios
- ✅ Updated all internal references

### New Files Created
- ✅ `patient-vitals-monitoring/README.md` - Comprehensive project overview
- ✅ `patient-vitals-monitoring/.gitignore` - Healthcare-specific ignores
- ✅ `patient-vitals-monitoring/MIGRATION_GUIDE.md` - This file

## 🔧 Updated References

### File Path Updates
All internal references were updated to reflect the new structure:

**Before:**
```markdown
- [Healthcare project README](../../confluent-healthcare/README.md)
- [Deployment guide](../../confluent-healthcare/DEPLOYMENT_GUIDE.md)
```

**After:**
```markdown
- [Healthcare project README](../Healthcare_README.md)
- [Deployment guide](../Healthcare_DEPLOYMENT_GUIDE.md)
```

### Lab References
Labs now reference files in the parent directory:
- Schemas: `../schemas/`
- SQL: `../sql/flink/` and `../sql/iceberg/`
- Producers: `../producers/`
- Consumers: `../consumers/`
- Agent: `../watsonx-agent/`

## 🎯 Using the New Structure

### For New Development
Work directly in the `patient-vitals-monitoring/` directory:

```bash
cd patient-vitals-monitoring

# Install dependencies
cd producers && pip install -r requirements.txt
cd ../consumers && pip install -r requirements.txt

# Configure environment
cp config/.env.example config/.env
# Edit config/.env with your credentials

# Run the system
cd producers && python synthetic_vitals_producer.py
cd ../consumers && python vitals_consumer.py
```

### For Labs
Follow the labs in the new location:

```bash
cd patient-vitals-monitoring/labs

# Start with Lab 1
cat lab1-confluent-setup/README.md

# Continue with Lab 2
cat lab2-testing-vitals-scenarios/README.md
```

## 🚀 Deployment

### Independent Deployment
The `patient-vitals-monitoring/` directory is now completely independent and can be:

1. **Deployed separately**: No dependencies on fraud detection code
2. **Version controlled independently**: Can have its own git repository
3. **Pushed to a separate repository**: Ready for clean separation

### Pushing to a New Repository

```bash
# Option 1: Create a new repository from this directory
cd patient-vitals-monitoring
git init
git add .
git commit -m "Initial commit: ICU Patient Vitals Monitoring System"
git remote add origin <your-new-repo-url>
git push -u origin main

# Option 2: Keep as a subdirectory in the existing repository
# (Current state - already done)
```

## ✅ Verification Checklist

Before removing the original `confluent-healthcare/` directory, verify:

- [ ] All files copied successfully to `patient-vitals-monitoring/`
- [ ] All internal references updated correctly
- [ ] Labs reference correct file paths
- [ ] README files are comprehensive
- [ ] .gitignore is appropriate
- [ ] Configuration templates are present
- [ ] No references to fraud detection content
- [ ] System can run independently

### Verification Commands

```bash
# Check all files are present
ls -la patient-vitals-monitoring/

# Verify no broken links in labs
cd patient-vitals-monitoring/labs
grep -r "confluent-healthcare" .
grep -r "../../" .

# Test producer
cd patient-vitals-monitoring/producers
python synthetic_vitals_producer.py --help

# Test consumer
cd patient-vitals-monitoring/consumers
python vitals_consumer.py --help
```

## 🔒 What Remains Separate

### Fraud Detection System (Unchanged)
The fraud detection system remains in its original location:
- `confluent-setup/` - Fraud detection Confluent setup
- `consumer-app/` - Fraud detection consumers
- `labs/part2-watsonx-orchestrate/fraud-alert-demo-knowledge/` - Fraud agent knowledge

### No Shared Components
The two systems are completely independent:
- ❌ No shared configuration files
- ❌ No shared schemas
- ❌ No shared Kafka topics
- ❌ No shared agent knowledge
- ❌ No shared implementation code

## 📝 Next Steps

### Immediate Actions
1. ✅ Verify the new structure works correctly
2. ✅ Test all producers and consumers
3. ✅ Run through the labs to ensure they work
4. ✅ Update any external documentation

### Optional Actions
1. Remove original `confluent-healthcare/` directory (after verification)
2. Create a separate git repository for `patient-vitals-monitoring/`
3. Update CI/CD pipelines if applicable
4. Update team documentation and onboarding materials

### Future Considerations
- Consider moving `patient-vitals-monitoring/` to its own repository
- Set up independent CI/CD for healthcare system
- Establish separate versioning and release process
- Create separate documentation site if needed

## 🤝 Support

If you encounter issues with the migration:

1. Check this migration guide
2. Review the [README](README.md)
3. Consult the [Healthcare Deployment Guide](Healthcare_DEPLOYMENT_GUIDE.md)
4. Check the [Labs README](labs/README.md)

## 📅 Migration History

- **Date**: 2026-05-06
- **Reason**: Separate healthcare and fraud detection systems for better organization
- **Scope**: Complete separation with independent structure
- **Status**: ✅ Complete

---

**Migration completed successfully** | **System ready for independent deployment**