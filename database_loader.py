import psycopg2
from langchain_core.documents import Document
from config import DATABASE_CONFIG


class HealthcareDataLoader:
    """Load healthcare data from PostgreSQL"""

    def __init__(self):
        self.config = DATABASE_CONFIG

    def connect(self):
        """Connect to PostgreSQL"""
        self.conn = psycopg2.connect(**self.config)
        self.cursor = self.conn.cursor()

    def load_patients(self, limit=200):
        """Load patient data from database"""
        query = """
        SELECT
            patient_id,
            first_name,
            last_name,
            age,
            gender,
            email,
            phone
        FROM healthcare.patients
        LIMIT %s;
        """

        self.cursor.execute(query, (limit,))
        results = self.cursor.fetchall()

        documents = []
        for row in results:
            patient_id, first_name, last_name, age, gender, email, phone = row

            content = f"""Patient ID: {patient_id}
Name: {first_name} {last_name}
Age: {age}
Gender: {gender}
Email: {email}
Phone: {phone}"""

            doc = Document(
                page_content=content,
                metadata={
                    "patient_id": patient_id,
                    "source": "postgresql_patients",
                    "type": "patient",
                },
            )
            documents.append(doc)

        return documents

    def load_admissions(self, limit=200):
        """Load admission data"""
        query = """
        SELECT
            a.admission_id,
            p.first_name,
            p.last_name,
            d.department_name,
            a.admission_date,
            a.discharge_date,
            a.status
        FROM healthcare.admissions a
        JOIN healthcare.patients p ON a.patient_id = p.patient_id
        JOIN healthcare.departments d ON a.department_id = d.department_id
        LIMIT %s;
        """

        self.cursor.execute(query, (limit,))
        results = self.cursor.fetchall()

        documents = []
        for row in results:
            admission_id, first_name, last_name, dept, admission_date, discharge_date, status = row

            content = f"""Admission ID: {admission_id}
Patient: {first_name} {last_name}
Department: {dept}
Admission Date: {admission_date}
Discharge Date: {discharge_date}
Status: {status}"""

            doc = Document(
                page_content=content,
                metadata={
                    "admission_id": admission_id,
                    "source": "postgresql_admissions",
                    "type": "admission",
                },
            )
            documents.append(doc)

        return documents

    def load_billing(self, limit=200):
        """Load billing data"""
        query = """
        SELECT
            b.billing_id,
            p.first_name,
            p.last_name,
            b.bill_amount,
            b.bill_date,
            b.payment_status
        FROM healthcare.billing b
        JOIN healthcare.patients p ON b.patient_id = p.patient_id
        LIMIT %s;
        """

        self.cursor.execute(query, (limit,))
        results = self.cursor.fetchall()

        documents = []
        for row in results:
            billing_id, first_name, last_name, amount, date, status = row

            content = f"""Billing ID: {billing_id}
Patient: {first_name} {last_name}
Amount: ${amount}
Date: {date}
Status: {status}"""

            doc = Document(
                page_content=content,
                metadata={
                    "billing_id": billing_id,
                    "source": "postgresql_billing",
                    "type": "billing",
                },
            )
            documents.append(doc)

        return documents

    def load_diagnoses(self, limit=200):
        """Load per-patient diagnosis data (needed for queries like 'list diabetic patients')"""
        query = """
        SELECT
            p.first_name,
            p.last_name,
            dg.diagnosis_name,
            dg.icd10_code,
            pd.diagnosed_date,
            pd.status
        FROM healthcare.patient_diagnoses pd
        JOIN healthcare.patients p ON pd.patient_id = p.patient_id
        JOIN healthcare.diagnoses dg ON pd.diagnosis_id = dg.diagnosis_id
        LIMIT %s;
        """

        self.cursor.execute(query, (limit,))
        results = self.cursor.fetchall()

        documents = []
        for row in results:
            first_name, last_name, diagnosis_name, icd10_code, diagnosed_date, status = row

            content = f"""Patient: {first_name} {last_name}
Diagnosis: {diagnosis_name} ({icd10_code})
Diagnosed Date: {diagnosed_date}
Status: {status}"""

            doc = Document(
                page_content=content,
                metadata={
                    "source": "postgresql_diagnoses",
                    "type": "diagnosis",
                },
            )
            documents.append(doc)

        return documents

    def load_all_data(self, limit=200):
        """Load all healthcare data"""
        self.connect()

        patients = self.load_patients(limit)
        admissions = self.load_admissions(limit)
        billing = self.load_billing(limit)
        diagnoses = self.load_diagnoses(limit)

        all_documents = patients + admissions + billing + diagnoses

        self.cursor.close()
        self.conn.close()

        return all_documents


if __name__ == "__main__":
    loader = HealthcareDataLoader()
    docs = loader.load_all_data()
    print(f"Loaded {len(docs)} documents")
    print("\nFirst document:")
    print(docs[0].page_content)
