# Flask Festival (RESTful, MySQL)

Prefix: `/api/` (χωρίς versioning). Περιλαμβάνει RESTful routes για users, sessions, festivals, performances,
Problem+JSON errors, Location headers, και ομοιόμορφο JSON (camelCase).

## Quick start
1) Φόρτωσε τη βάση από το festival.sql (αν δεν υπάρχει):
```
mysql -u root -p festival < /path/to/festival.sql
```
2) Ρύθμισε `.env` (δες `.env.example`).
3) Εγκατάσταση & εκκίνηση:
```
pip install -r requirements.txt
python app.py
```
4) Postman: κάνε Import το αρχείο `Flask_Festival_REST.postman_collection.json`.

