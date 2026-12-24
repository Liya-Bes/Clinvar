import pandas as pd
import mysql.connector

genes_df = pd.read_excel(
    "ClinVarDownloadDocumentation.xlsx",
    sheet_name="GenesToKeep"
)

genes_df = genes_df.drop_duplicates(
    subset=["Symbol"]
)

conn = mysql.connector.connect(
    host="localhost",
    user="clinvaruser",
    password="clinvarpass",
    database="clinvar"
)

cursor = conn.cursor()

count = 0

for _, row in genes_df.iterrows():

    gene_symbol = str(row["Symbol"]).strip()

    if not gene_symbol:
        continue

    cursor.execute(
        """
        INSERT IGNORE INTO Gene (GeneName, GeneSymbol)
        VALUES (%s, %s)
        """,
        (gene_symbol, gene_symbol)
    )

    count += 1

conn.commit()

print(f"Inserted {count} genes")

cursor.close()
conn.close()