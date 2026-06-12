# Project Distribution & Technical Overview

This document outlines the task distribution for the team and provides a technical breakdown of the libraries and methodologies used in the **Data Management Simulation**.

## 📚 Libraries & Dependencies

This project relies exclusively on the **Python Standard Library**, ensuring high portability and security.

| Library | Purpose | Implementation Context |
| :--- | :--- | :--- |
| `hashlib` | **Cryptographic Security** | Used for the `pbkdf2_hmac` algorithm to hash passwords securely. It provides the hashing power to ensure credentials are never stored in plain text. |
| `os` | **System Interaction** | Used to generate cryptographically strong random salts (`os.urandom`) and to verify the existence of the database file on disk. |
| `re` | **Pattern Matching** | Used for Regular Expressions to validate email formats, ensuring data consistency during user registration. |
| `json` | **Data Serialization** | Converts Python dictionaries/lists into a structured JSON string for storage in `database.json`, allowing for easy persistence. |

---

## 👥 Team Task Distribution

### 👤 Person 1: Security & Authentication Specialist
*   **Methodology:** Modular Security Design.
*   **Why:** Decoupling security logic from the UI ensures that sensitive operations (like hashing) can be updated or audited independently.
*   **Attributes:** `validate_email()`, `hash_password()`, `verify_password()`, `login()`.
*   **Error Management:** Uses **Regex** for format validation and returns specific status codes/tuples to the UI layer to prevent unauthorized access.
*   **Try/Catch:** Implemented in the login retry logic to manage state during authentication failures.
*   **Functionalities:** 
    *   Role-based registration (Admin, Teacher, Student).
    *   PBKDF2-SHA256 Password Hashing.
    *   Identity verification logic.

### 👤 Person 2: Data Persistence & Architecture Engineer
*   **Methodology:** JSON-based Flat File Database.
*   **Why:** JSON is lightweight and sufficient for this simulation. It avoids the overhead of a full SQL database while maintaining structured relationships.
*   **Attributes:** `database.json`, `sauvegarder()`, `charger()`, `administrateurs[]`.
*   **Error Management:** Implements file-check logic (`os.path.exists`) to prevent crashes during startup and handles missing keys using the `.get()` method.
*   **Try/Catch:** Applied during file I/O operations to catch permission errors or corrupted data streams.
*   **Functionalities:** 
    *   Dynamic data loading on application boot.
    *   Synchronized saving after every administrative or grade modification.
    *   Maintenance of the global data state.

### 👤 Person 3: User Experience & Business Logic Developer
*   **Methodology:** State-driven CLI (Command Line Interface).
*   **Why:** Provides a structured workflow for each user persona. The use of loops ensures the application stays active until a deliberate "Exit" command is given.
*   **Attributes:** `menu_admin()`, `saisir_notes()`, `afficher_mes_notes()`, retry counters.
*   **Error Management:** Input sanitization to prevent invalid menu choices from breaking the application.
*   **Try/Catch:** 
    *   Uses **`try/except ValueError`** extensively when receiving user input for IDs and Grades to prevent the program from crashing if a user enters non-numeric text.
*   **Functionalities:** 
    *   **Admin Dashboard:** Full CRUD (Create, Read, Delete) for user accounts.
    *   **Teacher Interface:** Grade recording and student directory viewing.
    *   **Student Portal:** Personal performance tracking and GPA calculation.
