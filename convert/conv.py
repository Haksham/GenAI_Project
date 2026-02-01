import os
import glob
import logging
import pandas as pd
import tabula

# Basic logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


def pdf2excel(input_pdf: str, output_excel: str) -> bool:
    """
    Convert a single PDF to Excel.
    Returns True on success (Excel or CSV fallback), False on failure.
    """
    current_path = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(current_path, input_pdf)
    excel_path = os.path.join(current_path, output_excel)

    # Validate input file
    if not os.path.exists(pdf_path):
        logging.error("PDF file not found: %s", pdf_path)
        return False

    try:
        # Read tables from PDF
        try:
            logging.info("Reading PDF: %s", pdf_path)
            tables = tabula.read_pdf(pdf_path, pages="all", multiple_tables=True)
        except Exception as e:
            logging.exception("Failed to read PDF with tabula: %s", pdf_path)
            return False

        if not tables:
            logging.warning("No tables detected in PDF: %s", pdf_path)
            return False

        # Combine all tables
        try:
            combined_table = pd.concat(tables, ignore_index=True)
        except Exception:
            logging.exception("Failed to concatenate tables for: %s", pdf_path)
            return False

        if combined_table.empty:
            logging.warning("Combined table is empty for PDF: %s", pdf_path)
            return False

        # Ensure output directory exists
        output_dir = os.path.dirname(excel_path) or "."
        os.makedirs(output_dir, exist_ok=True)

        # Try writing to Excel
        try:
            logging.info("Writing Excel file: %s", excel_path)
            combined_table.to_excel(excel_path, index=False)
            logging.info("Successfully wrote Excel: %s", excel_path)
            return True
        except Exception:
            logging.exception("Failed to write Excel. Will try CSV fallback.")

            # Fallback: write CSV instead
            csv_path = os.path.splitext(excel_path)[0] + ".csv"
            try:
                logging.info("Writing CSV fallback: %s", csv_path)
                combined_table.to_csv(csv_path, index=False)
                logging.info("Successfully wrote CSV fallback: %s", csv_path)
                return True
            except Exception:
                logging.exception("Failed to write CSV fallback: %s", csv_path)
                return False

    except Exception:
        # Catch any unexpected error in the whole flow
        logging.exception("Unexpected error while processing PDF: %s", pdf_path)
        return False


def main():
    current_path = os.path.dirname(os.path.abspath(__file__))
    os.chdir(current_path)

    pdf_input = glob.glob("*.pdf")

    if not pdf_input:
        logging.warning("No PDF files found in directory: %s", current_path)
        return

    success_count = 0
    failure_count = 0

    for pdf_filename in pdf_input:
        excel_output = f"{os.path.splitext(pdf_filename)[0]}.xlsx"
        logging.info("Starting conversion: %s -> %s", pdf_filename, excel_output)

        try:
            ok = pdf2excel(pdf_filename, excel_output)
            if ok:
                success_count += 1
                logging.info("Conversion succeeded for: %s", pdf_filename)
            else:
                failure_count += 1
                logging.error("Conversion failed for: %s", pdf_filename)
        except Exception:
            failure_count += 1
            logging.exception("Unhandled error during conversion for: %s", pdf_filename)

    logging.info(
        "Conversion complete. Success: %d, Failed: %d, Total: %d",
        success_count,
        failure_count,
        success_count + failure_count,
    )

    print(
        f"Conversion finished. Success: {success_count}, "
        f"Failed: {failure_count}, Total: {success_count + failure_count}"
    )


if __name__ == "__main__":
    main()
