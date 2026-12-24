from flask import Flask, render_template, request, jsonify
from flask import Response
from datetime import datetime
import mysql.connector

app = Flask(__name__)

# Helper function to connect to the ClinVar MySQL database
# Returns a MySQL database connection that can be used by routes
def get_connection():
    return mysql.connector.connect(host="localhost", 
                                   user="clinvaruser", 
                                   password="clinvarpass", 
                                   database="clinvar")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/search", methods=["POST"])
def search():
    data = request.get_json(silent=True) or {}

    fields = ["gene", "variant", "classification", "lab", "year"]
    values = {field: str(data.get(field) or "").strip() for field in fields}

    year = values["year"]
    if year:
        if not year.isdigit() or len(year) != 4 or not 1900 <= int(year) <= datetime.now().year:
            return jsonify({"error": "Please enter a valid four-digit year."}), 400

    #connect the MySQL search here.
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT
            G.GeneSymbol,
            V.VariantName,
            C.Classification,
            C.Lab,
            C.SCV,
            YEAR(C.DateLastEvaluated) AS Year
        FROM Gene G
        JOIN Variant V
            ON G.GeneID = V.GeneID
        JOIN Classification C
            ON V.VariationID = C.VariationID
        WHERE G.GeneSymbol = %s
    """

    parameters = [values["gene"]]

    # if any of the search fields other than gene are filled out
    # add to SQL query and append their values to the list of parameters

    if values["variant"]:
        query += " AND V.VariantName LIKE %s"
        parameters.append(f'%{values["variant"]}%')

    if values["classification"]:
        query += " AND C.Classification = %s"
        parameters.append(values["classification"])

    if values["lab"]:
        query += " AND C.Lab = %s"
        parameters.append(values["lab"])

    if values["year"]:
        query += " AND YEAR(C.DateLastEvaluated) = %s"
        parameters.append(int(values["year"]))

    query += """
        ORDER BY
            C.DateLastEvaluated DESC
    """

    cursor.execute(query, parameters)

    results = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify({"results": results})

@app.route("/details/<scv>")
def details(scv):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            g.GeneSymbol,
            v.VariationID,
            v.VariantName,
            v.VariantType,
            c.SCV,
            c.Classification,
            c.Lab,
            c.DateLastEvaluated,
            c.ReviewStatus,
            c.CollectionMethod,
            c.SubmittedPhenotypeInfo,
            c.ReportedPhenotypeInfo

        FROM Classification c

        JOIN Variant v
            ON c.VariationID = v.VariationID

        JOIN Gene g
            ON v.GeneID = g.GeneID

        WHERE c.SCV = %s
        """,
        (scv,)
    )

    result = cursor.fetchone()

    if result is None:
        cursor.close()
        conn.close()

        return jsonify(
            {
                "error": "No SCV found"
            }
        )

    variation_id = result["VariationID"]

    cursor.execute(
        """
        SELECT
            Assembly,
            Chromosome,
            StartPos,
            StopPos
        
        FROM VariantAssembly
        WHERE VariationID = %s
        """,
        (variation_id,)
    )

    assemblies = cursor.fetchall()

    result["assemblies"] = assemblies

    cursor.close()
    conn.close()
    return render_template("details.html", details=result)

@app.route("/details-export/<scv>")
def details_export(scv):

    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            g.GeneSymbol,
            v.VariationID,
            v.VariantName,
            v.VariantType,
            c.SCV,
            c.Classification,
            c.Lab,
            c.DateLastEvaluated,
            c.ReviewStatus,
            c.CollectionMethod,
            c.SubmittedPhenotypeInfo,
            c.ReportedPhenotypeInfo

        FROM Classification c

        JOIN Variant v
            ON c.VariationID = v.VariationID

        JOIN Gene g
            ON v.GeneID = g.GeneID

        WHERE c.SCV = %s
        """,
        (scv,)
    )

    result = cursor.fetchone()

    if result is None:
        cursor.close()
        conn.close()

        return jsonify(
            {
                "error": "No SCV found"
            }
        )

    cursor.close()
    con.close()

    lines = [
        "GeneSymbol|VariationID|VariantName|VariantType|SCV|"
        "Classification|Lab|DateLastEvaluated|ReviewStatus|"
        "CollectionMethod|SubmittedPhenotypeInfo|"
        "ReprtedPhenotypeInfo",

        f"{result['GeneSymbol']}|"
        f"{result['VariationID']}|"
        f"{result['VariantName']}|"
        f"{result['VariantType']}|"
        f"{result['SCV']}|"
        f"{result['Classification']}|"
        f"{result['Lab']}|"
        f"{result['DateLastEvaluated']}|"
        f"{result['ReviewStatus']}|"
        f"{result['CollectionMethod']}|"
        f"{result['SubmittedPhenotypeInfo']}|"
        f"{result['ReportedPhenotypeInfo']}"
    ]

    data = "\n".join(lines)

    return Response(
        data, 
        mimetype="text/plain",
        headers={
            "Content-Disposition":
            f"attachment; filename={scv}_Details.txt"
        }
    )

@app.route("/export")
def export():

    # read url search values
    gene = request.args.get("gene", "").strip()
    variant = request.args.get("variant", "").strip()
    classification = request.args.get("classification", "").strip()
    lab = request.args.get("lab", "").strip()
    year = request.args.get("year", "").strip()

    # Connect to the database
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Build query
    query = """
        SELECT
            G.GeneSymbol,
            V.VariantName,
            C.Classification,
            C.Lab,
            YEAR(C.DateLastEvaluated) AS Year
        FROM Gene G
        JOIN Variant V
            ON G.GeneID = V.GeneID
        JOIN Classification C
            ON V.VariationID = C.VariationID
        WHERE 1=1
    """
    parameters = []

    # filters
    if gene:
        query += " AND G.GeneSymbol = %s"
        parameters.append(gene)

    if variant:
        query += " AND V.VariantName LIKE %s"
        parameters.append(f"%{variant}%")

    if classification:
        query += " AND C.Classification = %s"
        parameters.append(classification)

    if lab:
        query += " AND C.Lab = %s"
        parameters.append(lab)

    if year:
        query += " AND YEAR(C.DateLastEvaluated) = %s"
        parameters.append(int(year))

    # sort by most recent
    query += """ 
        ORDER BY 
            C.DateLastEvaluated DESC,
            G.GeneSymbol ASC
    """

    # execute query
    cursor.execute(query, parameters)

    # get results
    results = cursor.fetchall()
    lines = [
        "Gene|Variant|Classification|Lab|Year"
    ]

    #build pipe separated files
    for row in results:

        lines.append(
            f"{row['GeneSymbol']}|"
            f"{row['VariantName']}|"
            f"{row['Classification']}|"
            f"{row['Lab']}|"
            f"{row['Year']}"
        )

    cursor.close()
    conn.close()

    data = "\n".join(lines)

    return Response(
        data,
        mimetype="text/plain",
        headers={
            "Content-Disposition":
            "attachment; filename=ClinVarResults.txt"
        }
    )



if __name__ == "__main__":
    app.run(debug=True)
