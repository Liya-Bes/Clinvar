# ClinVar Database

Use clinvar.sql to create the database.

1. Open MySQL:

sudo mysql

2. Create the database:

CREATE DATABASE clinvar;
EXIT;

3. Import the database dump from the repository root:

sudo mysql clinvar < Database/clinvar.sql


ClinVar Database

Tables

Gene
    Columns:
        GeneID
        GeneName
        GeneSymbol

Variant
    Columns:
        VariationID
        VariantName
        VariantType
        ProteinChange
        GeneID

Classification
    Columns:
        ClassificationID
        VariationID
        Classification
        Lab
        DateLastEvaluated
        ReviewStatus


Relationships

1 Gene -> Many Variants

1 Variant -> Many Classifications


Record Counts

Gene: 258
Variant: 253
Classification: 1459


Verify Import

sudo mysql

USE clinvar;

SELECT COUNT(*) FROM Gene;
SELECT COUNT(*) FROM Variant;
SELECT COUNT(*) FROM Classification;