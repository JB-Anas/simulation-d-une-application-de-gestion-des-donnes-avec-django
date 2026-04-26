# Installation & User Guide
## Simulation d'une Application de Gestion des Données

### Quick Start

#### For Python Users (Development):
```bash
python main.py
```

#### For End Users (Windows):
Simply run `GestionDonnees.exe`

---

### Application Features

**Three User Roles:**

1. **Administrateur** (Administrator)
   - Add new users
   - Delete users
   - View all users

2. **Étudiant** (Student)
   - View personal grades
   - See average score

3. **Enseignant** (Teacher)
   - Enter student grades
   - View student list

---

### Test Credentials

```
Administrator:
  Email: admin@mail.com
  Password: 123

Student:
  Email: ali@mail.com
  Password: abc

Teacher:
  Email: sara@mail.com
  Password: xyz
```

---

### System Requirements

**For Python Version:**
- Python 3.7+
- No external dependencies (uses standard library only)

**For Executable Version:**
- Windows 7 or later
- ~50MB disk space
- No Python installation required

---

### Files Included

```
├── main.py                    # Entry point
├── authentification.py        # Login/registration
├── admin.py                   # Admin functions
├── enseignant.py              # Teacher functions
├── etudiant.py                # Student functions
├── data.py                    # Data management
├── security.py                # Password hashing
├── database.json              # Persistent database
├── GestionDonnees.exe         # Standalone executable
└── SECURITY_ANALYSIS_AND_FIXES.md  # Security documentation
```

---

### Data Storage

User data is stored in `database.json` (created automatically on first run).

**Note:** Passwords are stored using PBKDF2-SHA256 hashing for security.

---

### Troubleshooting

**Q: Application won't start**
- Ensure Python 3.7+ is installed (for .py version)
- Check that all files are in the same directory
- Try running from Command Prompt to see error messages

**Q: Lost database**
- Delete `database.json` to reset with default users
- All new registrations will persist

**Q: Forgot password**
- Contact administrator
- Admin can delete and recreate user account

---

### Security Notes

✅ **What's Protected:**
- Passwords are encrypted using PBKDF2-SHA256
- Each password has unique salt
- Resistant to rainbow table attacks

⚠️ **What You Should Do (Production):**
- Change default admin password immediately
- Use strong passwords (8+ characters, mix of uppercase/lowercase/numbers/symbols)
- Keep `database.json` in a secure location
- Implement backups regularly
- Consider adding environment-based configuration

---

### For Developers

See `SECURITY_ANALYSIS_AND_FIXES.md` for detailed security analysis and recommendations.

---

**Version:** 1.0  
**Last Updated:** April 26, 2026
