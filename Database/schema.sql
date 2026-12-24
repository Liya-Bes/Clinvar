CREATE TABLE IF NOT EXISTS Gene (
    GeneID INT AUTO_INCREMENT PRIMARY KEY,

    GeneName VARCHAR(100) NOT NULL,
    GeneSymbol VARCHAR(45) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Variant (
    VariationID INT PRIMARY KEY,

    VariantName VARCHAR(255) NOT NULL,
    VariantType VARCHAR(45) NOT NULL,

    GeneID INT NOT NULL,

    FOREIGN KEY (GeneID)
        REFERENCES Gene(GeneID)
);

CREATE TABLE IF NOT EXISTS Classification (
    ClassificationID INT AUTO_INCREMENT PRIMARY KEY,

    VariationID INT NOT NULL,

    SCV VARCHAR(50) NOT NULL,

    Classification VARCHAR(100) NOT NULL,

    Lab VARCHAR(255),

    CollectionMethod VARCHAR(100),

    SubmittedPhenotypeInfo TEXT,

    ReportedPhenotypeInfo TEXT,

    DateLastEvaluated DATE,

    ReviewStatus VARCHAR(100),

    UNIQUE KEY ukey_scv (SCV),

    
    FOREIGN KEY (VariationID)
        REFERENCES Variant(VariationID)
);

CREATE TABLE IF NOT EXISTS VariantAssembly (
    VariantAssemblyID INT AUTO_INCREMENT PRIMARY KEY,

    VariationID INT NOT NULL,

    Assembly VARCHAR(20) NOT NULL,

    Chromosome VARCHAR(10),

    StartPos BIGINT,

    StopPos BIGINT,

    ReferenceAllele VARCHAR(255),

    AlternateAllele VARCHAR(255),

    UNIQUE KEY ukey_varAssembly (VariationID, Assembly),

    FOREIGN KEY (VariationID)
        REFERENCES Variant(VariationID)
);