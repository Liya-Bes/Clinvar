import mysql.connector
import gzip
import csv
import os
import urllib.request
from datetime import datetime

# Load all gene symbols and ID from gene table
def load_gene_lookup(cursor):

    # Get GeneID and GeneSymbol from database
    cursor.execute(
        """
        SELECT GeneID, GeneSymbol
        FROM Gene
        """
    )

    # Map GeneSymbol => GeneID
    gene_lookup = {}

    # Store each gene symbol and ID 
    for gene_id, gene_symbol in cursor.fetchall():
        gene_lookup[gene_symbol] = gene_id
    return gene_lookup

# Download up to date clinvar files and save them into downloads folder 
def download_clinvar_files():

    # Create directory if not existing
    os.makedirs(
        "downloads",
        exist_ok=True
    )

    # Download Clinvar variant summary file
    urllib.request.urlretrieve(
        (
            "https://ftp.ncbi.nlm.nih.gov/"
            "pub/clinvar/tab_delimited/"
            "variant_summary.txt.gz"
        ),
        "downloads/variant_summary.txt.gz"
    )

    # Download the Clinvar submission summary file
    urllib.request.urlretrieve(
        (
            "https://ftp.ncbi.nlm.nih.gov/"
            "pub/clinvar/tab_delimited/"
            "submission_summary.txt.gz"
        ),
        "downloads/submission_summary.txt.gz"
    )

# Connection to MySQL database
def get_connection():

    return mysql.connector.connect(
        host="localhost",
        user="clinvaruser",
        password="clinvarpass",
        database="clinvar"
    )

# CLinvar date to python date 
def convert_date(date_str):
    if not date_str or date_str == "-":
        return None

    try:
        return datetime.strptime(
            date_str,
            "%b %d, %Y"
        ).date()

    except ValueError:
        return None

# Read variant summary file and add to database   
def process_variant_summary(cursor, gene_lookup):

    # Open file
    with gzip.open(
        "downloads/variant_summary.txt.gz",
        "rt",
        encoding="utf-8"
    ) as file:

        # Read clinvar records
        reader = csv.DictReader(
            file,
            delimiter="\t"
        )

        # track what is being processed
        count = 0

        # Process each variant
        for row in reader:

            count += 1

            # Print progress every 100,000 rows
            if count % 100000 == 0:
                print(
                    f"Variant file: processed {count:,} rows"
                )

            # Get geneID associated with submitted gene symbol
            gene_symbol = row["GeneSymbol"]
            gene_id = gene_lookup.get(gene_symbol)

            # Skip genes we are not tracking
            if gene_id is None:
                continue

            # Insert variant info 
            cursor.execute(
                """
                INSERT IGNORE INTO Variant
                (
                    VariationID,
                    VariantName,
                    VariantType,
                    GeneID
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s
                )
                """,
                (
                    int(row["VariationID"]),
                    row["Name"],
                    row["Type"],
                    gene_id
                )
            )

            start_pos = None
            
            # Start pos to int value
            if row["Start"] and row["Start"] != "-":
                start_pos = int(row["Start"])

            stop_pos = None

            # Stop to an int value
            if row["Stop"] and row["Stop"] != "-":
                stop_pos = int(row["Stop"])

            # Insert assembly info for current variant
            cursor.execute(
                """
                INSERT IGNORE INTO VariantAssembly
                (
                    VariationID,
                    Assembly,
                    Chromosome,
                    StartPos,
                    StopPos,
                    ReferenceAllele,
                    AlternateAllele
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
                """,
                (
                    int(row["VariationID"]),
                    row["Assembly"],
                    row["Chromosome"],
                    start_pos,
                    stop_pos,
                    row["ReferenceAllele"],
                    row["AlternateAllele"]
                )
            )

# Read Clinvar submission summary file and add classification info to database
def process_submission_summary(cursor, gene_lookup):
    with gzip.open(
        "downloads/submission_summary.txt.gz",
        "rt",
        encoding="utf-8"
    ) as file:

        # Skip until header row found
        for line in file:
            if line.startswith("#VariationID\t"):
                header = (
                    line
                    .lstrip("#")
                    .strip()
                    .split("\t")
                )

                break

        # Read using extracted column names
        reader = csv.DictReader(
            file,
            fieldnames=header,
            delimiter="\t"
        )

        # Track what is being processed
        count = 0

        for row in reader:
            count += 1
            if count % 100000 == 0:
                print(
                    f"Submission file: processed {count:,} rows"
                )

            gene_symbol = row["SubmittedGeneSymbol"]
            gene_id = gene_lookup.get(gene_symbol)

            if gene_id is None:
                continue

            cursor.execute(
                """
                INSERT IGNORE INTO Classification
                (
                    VariationID,
                    SCV,
                    Classification,
                    Lab,
                    CollectionMethod,
                    SubmittedPhenotypeInfo,
                    ReportedPhenotypeInfo,
                    DateLastEvaluated,
                    ReviewStatus
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
                """,
                (
                    int(row["VariationID"]),
                    row["SCV"],
                    row["ClinicalSignificance"],
                    row["Submitter"],
                    row["CollectionMethod"],
                    row["SubmittedPhenotypeInfo"],
                    row["ReportedPhenotypeInfo"],
                    convert_date(row["DateLastEvaluated"]),
                    row["ReviewStatus"]

                )
            )

def main():
    download_clinvar_files()

    con = get_connection()
    cursor = con.cursor()
    gene_lookup = load_gene_lookup(cursor)
    process_variant_summary(cursor, gene_lookup)
    process_submission_summary(cursor, gene_lookup)
    con.commit()
    cursor.close()
    con.close()

if __name__=="__main__":
    main()
